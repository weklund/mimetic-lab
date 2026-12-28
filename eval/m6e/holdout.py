"""Booking cases, evaluation draws and comparisons to the locked control forecasts."""

from hashlib import sha256

import numpy as np

from .common import BATCH, HOLDOUT, SEED, TRIALS, require, stream
from .forecast import CANDIDATES, MASK, REGIMES, predict

WORLDS = "FLIJVKRMUZDX"
MODES = ("paired", "marginal", "drift2", "drift5", "loss3")
WIDTH = (56, 112, 224)


def truth(rule):
    """Independent of the forecasting module's controls. In percentage points."""
    profiles = {
        "F": (16, 0, 16, 0, 16, 16, 0),
        "L": (0, 12, 0, 12, 0, 12, 12),
        "I": (0, 0, 16, 16, 0, 16, 0),
        "J": (0, 0, 6, 6, 0, 6, 0),
        "V": (0, 0, 0, 12, 12, 12, 12),
        "K": (0, 0, 0, 16, 0, 0, 0),
        "R": (0, 0, 12, 12, 0, 0, 12),
        "M": (0, 16, 16, 16, 16, 16, 16),
        "X": (0, 0, 0, 12, 0, 0, 12),
    }
    if rule == "Z":
        return (truth("I")+truth("V"))//2
    if rule == "D":
        return np.maximum(truth("I")-10, 0)
    if rule == "U":
        return truth("M")
    return np.array(profiles[rule], dtype=np.int64)


def observations(i, j):
    n, rng = HOLDOUT[j], stream(3, i, j)
    limits = np.full(14, 800, dtype=np.uint16)
    limits[1::2] += (100*truth(WORLDS[i])).astype(np.uint16)
    counts = np.empty((TRIALS, 14, 2), dtype=np.int64)
    length = n*97//100
    for start in range(0, TRIALS, BATCH):
        u = rng.integers(10000, size=(BATCH, 14, n), dtype=np.uint16)
        target = u < limits[:, None]
        counts[start:start+BATCH, :, 0] = target.sum(2)
        counts[start:start+BATCH, :, 1] = target[:, :, :length].sum(2)
    return counts


def control_bounds(records, n, width, marginal):
    """Interval endpoints in units of 1/n. Marginals permit all dependence."""
    a, b, both = np.moveaxis(records.astype(np.int64), -1, 0)
    if marginal:
        return np.maximum(a+b-2*width-n, 0), np.minimum(np.minimum(a, b)+width, n)
    return np.maximum(both-width, 0), np.minimum(both+width, n)


def feasible(controls, counts, n, width, mode):
    require(mode in MODES, "unknown analysis")
    low, high = control_bounds(controls, n, width, mode == "marginal")
    loss = mode == "loss3"
    observed = counts[:, :, int(loss)]
    missing = 3*n//100 if loss else 0
    lo = np.maximum(0, observed-width)
    hi = np.minimum(n, observed+missing+width)
    drift = {"drift2": 2, "drift5": 5}.get(mode, 0)*n//100
    left = lo[:, 1::2]-hi[:, ::2]-drift
    right = hi[:, 1::2]-lo[:, ::2]+drift
    # One common parameter must fit every active cell simultaneously.
    for k in range(7):
        active = MASK[:, k]
        low[:, active] = np.maximum(low[:, active], left[:, k, None])
        high[:, active] = np.minimum(high[:, active], right[:, k, None])
        excludes_zero = (left[:, k] > 0) | (right[:, k] < 0)
        high[excludes_zero[:, None] & ~active] = -1
    return low <= high


def classification(possible, rule):
    size = possible.sum(axis=1)
    included = {r: possible[:, i] for i, r in enumerate(CANDIDATES)}
    inside = included.get(rule, np.zeros(len(size), dtype=bool))
    outcomes = dict(empty=size == 0, multiple=size > 1, correct=(size == 1) & inside,
                    wrong=(size == 1) & ~inside, true_multiple=(size > 1) & inside)
    outcomes.update({"includes_"+r: v for r, v in included.items()})
    return {k: int(x.sum()) for k, x in outcomes.items()}


def errors(forecasts, counts, rule, n):
    """Scores after forecasting. Never used for fitting or compatibility."""
    obs = counts[:, 1::2, 0]-counts[:, ::2, 0]
    target = truth(rule)
    data = {}
    for label, f in zip(("paired", "product"), forecasts, strict=True):
        maxima = np.abs(f-n*obs[:, None, :]).max(axis=2)
        if rule in CANDIDATES:
            k = CANDIDATES.index(rule)
            err = np.abs(100*f[:, k, :]-target*n*n).max(axis=1)
            data[label+"_accurate"] = int((err <= 2*n*n).sum())
            nearest = maxima[:, k]
        else:
            nearest = maxima.min(axis=1)
        data[label+"_error_sum"] = int(nearest.sum())
    return data


def evaluate(controls, counts, i, j):
    n, rule = HOLDOUT[j], WORLDS[i]
    require(counts.shape == (TRIALS, 14, 2), "incorrect holdout sample")
    rows = []
    for z, regime in enumerate(REGIMES):
        fitted = controls[z, j]
        performance = errors(predict(fitted, n), counts, rule, n)
        for mode in MODES:
            possible = feasible(fitted, counts, n, WIDTH[j], mode)
            events = classification(possible, rule)
            if mode == "paired":
                events.update({k: v for k, v in performance.items() if k.endswith("_accurate")})
            rows.append(dict(regime=regime, mode=mode, events=events,
                             **({k: v for k, v in performance.items() if k.endswith("_sum")}
                                if mode == "paired" else {})))
    return dict(stage=3, rule=rule, n=n, seed=[SEED, 3, i, j], totals=counts.sum(0).tolist(),
                digest=sha256(counts.astype("<u2").tobytes()).hexdigest(), analyses=rows)


def simulate(i, j, controls):
    return evaluate(controls, observations(i, j), i, j)

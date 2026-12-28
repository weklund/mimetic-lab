"""Finite study. Keep each history intact through all ten tests."""

from itertools import product
from math import lcm

import numpy as np

from .laws import CELLS, HISTORIES, RULES, law, require

TRIALS = 16_384
BATCH = 128
SEED = 106630
BUDGETS = ((400, 10), (1600, 10), (4800, 10), (12800, 10), (4800, 5))
GRID = tuple(product(range(len(RULES)), range(len(BUDGETS))))
PANELS = tuple(product(("neutral", "strong"), CELLS))
EVENTS = ("persistence", "linked", "action", "triple", "any_action",
          "residual", "resistance", "simple", "strict", "strong_y")


def lookup(rule, uptake):
    laws = [law(rule, uptake, "gone", "delay", record, "paid", cell) for record, cell in PANELS]
    scale = lcm(*(p.denominator for probs in laws for p in probs))
    require(0 < scale <= 2**32, "uint32 draw domain")
    # A repeated-index table is inverse CDF sampling with strict upper endpoints.
    ids = np.arange(len(HISTORIES), dtype=np.uint8)
    indexes = np.stack([np.repeat(ids, [int(p*scale) for p in probs]) for probs in laws])
    require(indexes.shape == (4, scale), "lookup domain")
    return scale, indexes


def draw(rng, indexes, n, size):
    """Return trial by cell by history counts. No resampling between tests."""
    draws = rng.integers(0, indexes.shape[1], size=(size, 4, n), dtype=np.uint32)
    outcome = indexes[np.arange(4)[None, :, None], draws]
    offset = len(HISTORIES)*np.arange(size*4).reshape(size, 4, 1)
    shape = (size, 4, len(HISTORIES))
    return np.bincount((outcome+offset).ravel(), minlength=size*4*len(HISTORIES)).reshape(shape)


def positive(counts, weights, n):
    """One-sided positive call using the registered two-sided 1.96 cutoff."""
    require(1 <= n <= 3200, "outside int64 design range")
    a = np.asarray(counts, dtype=np.int64)
    w = np.asarray(weights, dtype=np.int64)
    signal = a @ w
    variance = (a*(n-a)) @ (w*w)
    # 1.96 = 49/25. With sum of absolute weights <= 6 the left side is < 8e14.
    return (variance > 0) & (signal > 0) & (625*n*signal**2 > 2401*variance)


def score(hist, n):
    def total(select):
        return hist[:, :, [select(h) for h in HISTORIES]].sum(axis=2, dtype=np.int64)

    def neutral(a):
        return positive(a[:, :2], (-1, 1), n)

    y = total(lambda h: h[1] == "T")
    z = total(lambda h: h[2] == "T")
    persist = neutral(y)
    act = neutral(z)
    residual = positive(z[:, 2:], (-1, 1), n)
    resist = positive(z, (1, -1, -2, 2), n)
    simple = persist & act & residual
    return dict(persistence=persist, linked=neutral(total(lambda h: h[:2] == "TT")),
                action=act, triple=neutral(total(lambda h: h == "TTT")),
                any_action=neutral(total(lambda h: h[2] != "B")),
                residual=residual, resistance=resist, simple=simple, strict=simple & resist,
                strong_y=positive(y[:, 2:], (-1, 1), n))


def simulate(index):
    i, j = index
    rule = RULES[i]
    budget, uptake = BUDGETS[j]
    seed = [SEED, i, j]
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed)))
    scale, indexes = lookup(rule, uptake)
    aggregate = np.zeros((4, len(HISTORIES)), dtype=np.int64)
    events = dict.fromkeys(EVENTS, 0)
    for _ in range(0, TRIALS, BATCH):
        hist = draw(rng, indexes, budget//4, BATCH)
        aggregate += hist.sum(axis=0)
        for key, values in score(hist, budget//4).items():
            events[key] += int(values.sum())
    require(np.all(aggregate.sum(axis=1) == budget//4*TRIALS), "lost observers")
    return dict(rule=rule, n=budget, uptake_pct=uptake, seed=seed, scale=scale, trials=TRIALS,
                histories=aggregate.tolist(), events=events)

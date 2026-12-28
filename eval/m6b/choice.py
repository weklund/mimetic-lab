"""Q2. Keep unconditional naming separate from a ratio among those naming."""

from fractions import Fraction as F
from itertools import product
from math import sqrt

import numpy as np

from eval.m6a.analysis import critical
from .common import BATCH, TRIALS, W, count, effect, require, stream

BASE = (350, 350)
RATES = {
    "flat": (BASE, BASE),
    "identity": (BASE, (450, 250)),
    "willingness": (BASE, (450, 450)),
    "mixed": (BASE, (450, 350)),
    "salience": ((455, 245), (585, 315)),
    "private_drop": ((250, 450), BASE),
}
GRID = list(product(RATES, (3200, 4800, 6880, 12800)))


def arms(case):
    ps, vs = RATES[case]
    return (BASE, ps, BASE, vs)


def truth(case):
    t = [F(x, 1000) for x, _ in arms(case)]
    a = [F(x+y, 1000) for x, y in arms(case)]
    q = [x/y for x, y in zip(t, a)]
    return dict(T=effect(t), A=effect(a), S=2*effect(t)-effect(a), q=effect(q),
                private=t[1]-t[0], visible=t[3]-t[2])


def ballots(rng, case, n, batch):
    x, y = np.array(arms(case)).T
    u = rng.integers(0, 1000, (batch, n//32, 2, 4, 4), dtype=np.uint16)
    return (u < x[:, None]).sum(axis=(2, 4)), (u < (x+y)[:, None]).sum(axis=(2, 4))


def interval(estimate, se, blocks, level, limit):
    width = critical(blocks-1, level)*se
    lo = np.maximum(-limit, estimate-width)
    hi = np.minimum(limit, estimate+width)
    return np.where(se > 0, lo, -limit), np.where(se > 0, hi, limit)


def analyze(t, a):
    """Counts have axes experiment, block, arm. Ratio uses pooled arm denominators."""
    require(t.shape == a.shape and t.ndim == 3 and t.shape[2] == 4 and t.shape[1] >= 2
            and ((0 <= t) & (t <= a) & (a <= 8)).all(), "invalid Q2 counts")
    blocks = t.shape[1]
    result = {}

    def add(name, estimate, se, limit):
        level = .975 if name in ("A", "q") else .95
        result[name] = interval(estimate, se, blocks, level, limit)
        if level == .975:
            result[name+"_90"] = interval(estimate, se, blocks, .9, limit)

    t_gap = (t*W).sum(axis=2)
    a_gap = (a*W).sum(axis=2)
    for name, x, limit in (("T", t_gap, 2), ("A", a_gap, 2), ("S", 2*t_gap-a_gap, 4),
                           ("private", t[..., 1]-t[..., 0], 1), ("visible", t[..., 3]-t[..., 2], 1)):
        add(name, x.mean(axis=1)/8, x.std(axis=1, ddof=1)/(8*sqrt(blocks)), limit)

    totals = a.sum(axis=1)
    valid = (totals > 0).all(axis=1)
    denom = np.maximum(totals, 1)
    q = t.sum(axis=1)/denom
    # Form integer residual numerators first, preserving exact zero variance.
    residual = t*totals[:, None, :] - a*t.sum(axis=1)[:, None, :]
    z = (residual*(np.asarray(W)*blocks) /
         (denom[:, None, :].astype(float)**2)).sum(axis=2)
    se = z.std(axis=1, ddof=1)/sqrt(blocks)
    add("q", (q*W).sum(axis=1), np.where(valid, se, 0), 2)
    return result


def events(intervals, targets):
    rates = {}
    for key, value in targets.items():
        lo, hi = intervals[key]
        rates[key+"_positive"] = lo > 0
        rates[key+"_negative"] = hi < 0
        rates[key+"_coverage"] = (lo <= float(value)) & (hi >= float(value))
    for key in ("A", "q"):
        lo, hi = intervals[key+"_90"]
        rates[key+"_equivalent"] = (lo > -.05) & (hi < .05)
    rates["both_positive"] = rates["A_positive"] & rates["q_positive"]
    rates["identity_only"] = rates["q_positive"] & rates["A_equivalent"]
    rates["naming_only"] = rates["A_positive"] & rates["q_equivalent"]
    rates["either"] = (rates["A_positive"] | rates["q_positive"] |
                       rates["A_negative"] | rates["q_negative"])
    rates["gap_without_visible"] = (rates["T_positive"] & ~rates["visible_positive"]
                                    & ~rates["visible_negative"])
    return rates


def simulate(index):
    case, n = GRID[index]
    targets = truth(case)
    rng = stream(2, index)
    rates = {}
    totals = np.zeros((4, 3), dtype=np.int64)
    for _ in range(TRIALS//BATCH):
        t, a = ballots(rng, case, n, BATCH)
        count(rates, **events(analyze(t, a), targets))
        totals += np.stack([x.sum(axis=(0, 1)) for x in (t, a-t, 8-a)], axis=1)
    require((totals.sum(axis=1) == TRIALS*n//4).all(), "lost votes")
    return [dict(index=index, case=case, n=n, events=rates, outcomes=totals.tolist())]

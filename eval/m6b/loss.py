"""Q1. Hold complete ballots fixed across paired losses at equal marginal rates."""

from fractions import Fraction as F
from itertools import product

import numpy as np

from eval.m6a.analysis import contrast, naive
from .common import BATCH, TRIALS, count, effect, require, stream

PROFILES = (("independent", 3200), ("independent", 4800), ("independent", 6880),
            ("varying", 4800), ("null", 4800))
# b in the PS and VS arms. None means independent loss.
TILTS = {"random": (None, None), "shy_match": (None, 1), "shy_other": (None, 0),
         "inflate": (1, 0), "attenuate": (0, 1)}
STEPS = (1, 2, 4, 6, 8, 10)  # half percentage points
GRID = [(0, "complete")] + list(product(STEPS, TILTS))


def law(profile, step, pattern):
    """Exact, marginal binary law. The target loss is affine in slot probability."""
    p = [F(i, 100) for i in (35, 35, 35, 35 if profile == "null" else 45)]
    ps, vs = TILTS[pattern] if step else (None, None)
    r = F(step, 200)
    slopes = [x if b is None else (x + 3*b)/4 for x, b in zip(p, (None, ps, None, vs))]
    m = [r*x for x in slopes]
    observed = [x-y for x, y in zip(p, m)]
    center = effect(observed)
    scale = 2 + effect(slopes)
    return dict(p=p, lost=m, observed=observed, truth=effect(p),
                minimum=center-2*r, maximum=center+2*r, available=center/(1-r),
                crossing=effect(p)/scale)


def seats(rng, profile, n, batch):
    """p in integer percent. Four consecutive slots in each reader-arm."""
    blocks = n//32
    p = np.array([35, 35, 35, 35 if profile == "null" else 45], dtype=np.int32)[:, None]
    if profile == "varying":
        def sign(readers):
            shape = (batch, blocks, readers, 1, 1)
            return 2*rng.integers(0, 2, shape, dtype=np.int16)-1
        p = p + np.array([2, -2], dtype=np.int32)[:, None, None] + 3*sign(1) + 2*sign(2)
        p[..., 3:4, :] += 15*sign(1)
    u = rng.integers(0, 80000, (batch, blocks, 2, 4, 4), dtype=np.uint32)
    return p, u


def mask(u, p, step, tilt):
    """Within each latent choice interval lose its first slots. All units are 1/80000."""
    a = 4*p if tilt is None else p + 300*tilt
    return (u < step*a) | ((u >= 800*p) & (u < 800*p + step*(400-a)))


def series(p, u):
    """Reuse arm counts across the 30 loss alternatives for each batch."""
    target = u < 800*p
    full = target.sum(axis=(2, 4))
    yield full, np.zeros_like(full)
    for step in STEPS:
        lost = mask(u, p, step, None)
        t = full - (lost & target).sum(axis=(2, 4))
        m = lost.sum(axis=(2, 4))
        yield t, m
        edits = {}
        for j, b in ((1, 1), (1, 0), (3, 1), (3, 0)):
            skip = mask(u[..., j, :], p[..., j, :], step, b)
            removed = (skip & target[..., j, :]).sum(axis=(2, 3))
            edits[j, b] = full[..., j]-removed, skip.sum(axis=(2, 3))
        for pattern in list(TILTS)[1:]:
            tx, mx = t.copy(), m.copy()
            for j, b in zip((1, 3), TILTS[pattern]):
                if b is not None:
                    tx[..., j], mx[..., j] = edits[j, b]
            yield tx, mx


def simulate(index):
    profile, n = PROFILES[index]
    rng = stream(1, index)
    d = 0. if profile == "null" else .1
    rows = [dict(index=index, profile=profile, n=n, half_points=s, pattern=name, events={})
            for s, name in GRID]
    totals = np.zeros((len(rows), 2, 4), dtype=np.int64)
    for _ in range(TRIALS//BATCH):
        for j, (row, (t, m)) in enumerate(zip(rows, series(*seats(rng, profile, n, BATCH)),
                                              strict=True)):
            _, _, lo, hi = contrast(t, m, 8, "gap")
            ok, _, a, b = naive(t, m, 8)
            count(row["events"], positive=lo > 0, negative=hi < 0, coverage=(lo <= d) & (d <= hi),
                  naive_positive=ok & (a > 0), naive_negative=ok & (b < 0), undefined=~ok)
            totals[j, 0] += t.sum(axis=(0, 1))
            totals[j, 1] += m.sum(axis=(0, 1))
    for row, (t, m) in zip(rows, totals):
        require((t+m <= n*TRIALS//4).all(), "invalid response totals")
        row.update(target=t.tolist(), missing=m.tolist())
    return rows

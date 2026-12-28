"""Draw complete linked histories. Work in counts to compare strict thresholds."""

from itertools import product
from math import lcm

import numpy as np

from .laws import ARMS, HISTORIES, RULES, law, require

BATCH = 64
TRIALS = 8192
SEED = 106640
BUDGETS = ((3200, 10), (12800, 10), (51200, 10), (51200, 5))
GRID = tuple(product(range(len(RULES)), range(len(BUDGETS))))
PANELS = (("public", "hold", "limited"), ("public", "release", "limited"),
          ("private", "hold", "limited"), ("public", "hold", "open"))
EVENTS = ("release_y", "release_z", "release_both", "raw_y", "raw_z", "known",
          "adjusted", "weak", "limited_z", "open_z", "both_z", "open_w")


def lookup(rule, private):
    cells = [law(rule, private, v, r, "strong", m, a) for v, r, m in PANELS for a in ARMS]
    scale = lcm(*(p.denominator for cell in cells for p in cell))
    require(0 < scale <= 2**32, "invalid uint32 draw domain")
    ids = np.arange(len(HISTORIES), dtype=np.uint8)
    table = np.stack([np.repeat(ids, [int(p*scale) for p in cell]) for cell in cells])
    require(table.shape == (8, scale), "inverse CDF domain")
    return table


def draw(rng, table, n, size):
    u = rng.integers(table.shape[1], size=(size, 8, n), dtype=np.uint32)
    labels = table[np.arange(8)[None, :, None], u]
    offsets = np.arange(size*8).reshape(size, 8, 1)*len(HISTORIES)
    shape = (size, 8, len(HISTORIES))
    return np.bincount((labels+offsets).ravel(), minlength=size*8*len(HISTORIES)).reshape(shape)


def positive(signal, variance, n):
    """Compare 625 n signal² > 2401 variance. Both sides can exceed int64 for C."""
    require(1 <= n <= 6400 and np.all(variance >= 0), "check variance or cell size")
    return np.fromiter((s > 0 and v > 0 and 625*n*int(s)**2 > 2401*int(v)
                        for s, v in zip(signal, variance, strict=True)), dtype=bool, count=len(signal))


def moments(count, n, squares=None):
    """Return pair deltas times n, and their plug-in variances times n³."""
    if squares is None:
        squares = count
    var = n*squares-count*count
    return count[:, 1::2]-count[:, ::2], var[:, ::2]+var[:, 1::2]


def adjusted(x, y, xy, n):
    """First-order uncertainty for Y_A X_B - Y_B X_A, preserving X/Y covariance."""
    dx, vx = moments(x, n)
    dy, vy = moments(y, n)
    cross = n*xy-x*y
    cov = cross[:, ::2]+cross[:, 1::2]
    signal = dy[:, 0]*dx[:, 2]-dy[:, 2]*dx[:, 0]
    # Variance times n^5. The six terms together are bounded by 8*n^4.
    variance = np.zeros(len(x), dtype=np.int64)
    for i, j in ((0, 2), (2, 0)):
        variance += (dy[:, j]**2*vx[:, i]+dx[:, j]**2*vy[:, i]
                     -2*dy[:, j]*dx[:, j]*cov[:, i])
    return positive(signal, variance, n)


def score(hist, private, n):
    require(0 < n <= 6400 and private in (5, 10), "outside finite grid")
    x = hist[:, :, :9].sum(axis=2, dtype=np.int64)
    xy = hist[:, :, :3].sum(axis=2, dtype=np.int64)
    y = hist[:, :, [h[1] == "T" for h in HISTORIES]].sum(axis=2, dtype=np.int64)
    z = hist[:, :, ::3].sum(axis=2, dtype=np.int64)
    t, o = (hist[:, :, HISTORIES.index(h)] for h in ("TBT", "TBO"))
    dx, _ = moments(x, n)
    dy, vy = moments(y, n)
    dz, vz = moments(z, n)
    dw, vw = moments(t-o, n, t+o)

    def gap(d, v, j):
        return positive(d[:, 0]-d[:, j], v[:, 0]+v[:, j], n)

    ry, rz = gap(dy, vy, 1), gap(dz, vz, 1)
    # Multiply the known benchmark by two to avoid fractions.
    k = private//5
    known = positive(k*dy[:, 0]-2*dy[:, 2], k*k*vy[:, 0]+4*vy[:, 2], n)
    limited = positive(dz[:, 0], vz[:, 0], n)
    opened = positive(dz[:, 3], vz[:, 3], n)
    return dict(release_y=ry, release_z=rz, release_both=ry & rz,
                raw_y=gap(dy, vy, 2), raw_z=gap(dz, vz, 2), known=known,
                adjusted=adjusted(x, y, xy, n), weak=(dx[:, 0] <= 0) | (dx[:, 2] <= 0),
                limited_z=limited, open_z=opened, both_z=limited & opened,
                open_w=positive(dw[:, 3], vw[:, 3], n))


def simulate(index):
    i, j = index
    rule = RULES[i]
    budget, private = BUDGETS[j]
    seed = [SEED, i, j]
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed)))
    table = lookup(rule, private)
    totals = np.zeros((8, len(HISTORIES)), dtype=np.int64)
    events = dict.fromkeys(EVENTS, 0)
    for _ in range(0, TRIALS, BATCH):
        hist = draw(rng, table, budget//8, BATCH)
        totals += hist.sum(axis=0)
        for key, values in score(hist, private, budget//8).items():
            events[key] += int(values.sum())
    require(np.all(totals.sum(axis=1) == budget//8*TRIALS), "lost histories")
    return dict(rule=rule, n=budget, private_pct=private, seed=seed, scale=table.shape[1],
                trials=TRIALS, histories=totals.tolist(), events=events)

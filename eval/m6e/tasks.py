"""Final-response laws and event estimators for questions one and two."""

from itertools import product

import numpy as np

from .common import BATCH, BUDGETS, SEED, TRIALS, require, stream

INITIAL = {
    "F": ((6, 8, 10, 8), (2, 2, 2, 2)),
    "M": ((6, 8, 10, 0), (8, 8, 8, 2)),
    "I": ((6, 8, 10, 0), (2, 2, 8, 2)),
    "P": ((6, 8, 10, 0), (5, 5, 8, 2)),
    "S": ((6, 8, 10, 0), (8, 8, 8, 2)),
    "W": ((6, 1, 10, 0), (2, 2, 8, 2)),
    "A": ((6, 8, 10, 0), (2, 2, 8, 2)),
}
AUDIENCE = "NEVKHBX"
PANELS = "PEVBK"
WEIGHTS = {"past": (-1, 1, -1, 1, 0), "current": (-1, -1, 1, 1, 0),
           "joint": (1, -1, -1, 1, 0), "link": (0, 0, 0, -1, 1)}


def first_law(rule):
    gains, survival = INITIAL[rule]
    cells = []
    for i, strong, shown in product(range(4), range(2), range(2)):
        gain = 100*gains[i]*shown
        if strong:
            kept = gain*survival[i]//10
            require((gain-kept) % 4 == 0, "fractional redirect")
            cells.append((700+kept, 4200-gain+(gain-kept)//4, 5100+3*(gain-kept)//4))
        else:
            cells.append((3500+gain, 3500-gain, 3000))
    return cells


def audience_law(rule):
    cells = []
    for benign, panel, shown in product(range(2), PANELS, range(2)):
        flags = dict(N=False, E=panel in "EBK", V=panel in "VBK", K=panel == "K",
                     H=panel == "K" and not benign, B=panel in "BK", X=panel in "VBK")
        gain = shown*(200+400*flags[rule])
        cells.append((1000+gain, 1000, 8000-gain))
    return cells


def positive(d, v, n):
    # Variances carry n³ (linear contrasts) or n^5 (products). Python integers
    # prevent overflow when squaring a product contrast and clearing denominators.
    require(np.all(v >= 0), "negative variance")
    return np.fromiter((a > 0 and b > 0 and 625*n*int(a)**2 > 2401*int(b)
                        for a, b in zip(d, v, strict=True)), bool, count=len(d))


def moments(counts, n):
    v = counts*(n-counts)
    return counts[:, 1::2]-counts[:, ::2], v[:, 1::2]+v[:, ::2]


def first_events(counts, n):
    d, v = moments(counts, n)
    # Neutral and strong pairs for R, T, J, H, in that order.
    a, b, c, e = (d[:, k] for k in (5, 2, 3, 4))
    variance = b*b*v[:, 5]+a*a*v[:, 2]+e*e*v[:, 3]+c*c*v[:, 4]
    call = positive(a*b-c*e, variance, n)
    gate = np.ones(len(d), dtype=bool)
    for k in (2, 4):
        # 1.96 sqrt(v/n³) <= .04.
        gate &= (50*d[:, k] > n) & (v[:, k] > 0) & (2401*v[:, k] <= n**3)
    return dict(no_leverage=~gate, gated=call & gate, ungated=call,
                raw=positive(a-c, v[:, 5]+v[:, 3], n),
                rehearsal=positive(b-d[:, 0], v[:, 2]+v[:, 0], n),
                highlight=positive(d[:, 6], v[:, 6], n))


def audience_events(counts, n):
    d, v = moments(counts, n)
    events = {}
    links = []
    for name, begin in (("booking", 0), ("benign", 5)):
        for key, weights in WEIGHTS.items():
            # The factor 1/2 on both audience averages cancels for a sign test.
            signal = d[:, begin:begin+5] @ weights
            var = v[:, begin:begin+5] @ np.square(weights)
            events[name+"_"+key] = positive(signal, var, n)
            if key == "link":
                links.append((signal, var))
    events["link_gap"] = positive(links[0][0]-links[1][0], links[0][1]+links[1][1], n)
    events["endpoints"] = positive(d[:, 4]-d[:, 0], v[:, 4]+v[:, 0], n)
    events["link_both"] = events["link_gap"] & events["booking_link"]
    return events


def simulate(stage, i, j):
    rule = (tuple(INITIAL) if stage == 1 else AUDIENCE)[i]
    cells = first_law(rule) if stage == 1 else audience_law(rule)
    cuts = np.cumsum(cells, axis=1).astype(np.uint16)
    n, rng = BUDGETS[j], stream(stage, i, j)
    totals = np.zeros((len(cells), 3), dtype=np.int64)
    events = {}
    for _ in range(0, TRIALS, BATCH):
        u = rng.integers(10000, size=(BATCH, len(cells), n), dtype=np.uint16)
        t = (u < cuts[:, 0, None]).sum(2, dtype=np.int64)
        any_name = (u < cuts[:, 1, None]).sum(2, dtype=np.int64)
        totals += np.stack((t, any_name-t, n-any_name), axis=2).sum(0)
        scores = (first_events if stage == 1 else audience_events)(t, n)
        for key, calls in scores.items():
            events[key] = events.get(key, 0)+int(calls.sum())
    require(np.all(totals.sum(1) == n*TRIALS), "missing observers")
    return dict(stage=stage, rule=rule, n=n, seed=[SEED, stage, i, j],
                totals=totals.tolist(), events=events)

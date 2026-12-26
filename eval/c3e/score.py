"""Paired factorial comparisons. The independent unit is the group index."""

from math import log, sqrt

import numpy as np

from eval.feasibility import contrast_bounds
from .model import N, OPENINGS, PANELS, RULES

# Each tuple has the score, admissible lower and upper endpoints (None for
# a one-sided minimum), and one or more ordered pairs. An asterisk denotes
# the split opening. Interaction uses two signed pair differences.
TESTS = {
    "L141": ("hit", .30, None, ("A11-R4",)),
    "L142": ("hit", .20, None, ("A11-A4",)),
    "L143": ("hit", .20, None, ("S11-S4",)),
    "L144": ("hit", .15, None, ("A11-S4", "S11-A4")),
    "L145": ("hit", -.05, .05, ("A4-S4", "A11-S11")),
    "L146": ("hit", .05, None, ("A7-S7",)),
    "L147": ("hit", -.10, .10, ("A11-S11-A4+S4",)),
    "L148": ("hit", -.05, .05, ("R4-S4", "R7-S7", "R11-S11")),
    "L149": ("sustained", .15, None, ("A11-A4", "S11-S4")),
    "L150": ("time", 24, None, ("A4-A11", "S4-S11")),
    "L151": ("hit", .15, None, ("*A11-S4", "*S11-A4")),
    "L152": ("hit", .05, None, ("C-A4",)),
}


def interval(estimate, width, low, high):
    margin = width * sqrt(log(760) / (2*N))
    left, right = estimate - margin, estimate + margin
    if left >= low and (high is None or right <= high):
        status = "reproduced"
    elif right < low or (high is not None and left > high):
        status = "refuted"
    else:
        status = "stated"
    return dict(estimate=estimate, lower=left, upper=right, status=status)


def verdict(states):
    if "refuted" in states:
        return "refuted"
    return "stated" if "stated" in states else "reproduced"


def feasibility():
    if sum(len(test[3]) for test in TESTS.values()) != 19:
        raise ValueError("Expected nineteen components")
    for claim, (metric, low, high, _) in TESTS.items():
        span = 240 if metric == "time" else 2 if claim == "L147" else 1
        # U is invariant to rescaling within a panel and to clipping.
        bound = .8*span if claim in {"L142", "L143", "L149", "L150", "L152"} else span
        if contrast_bounds([0, bound], [0, bound], low)["excluded"]:
            raise ValueError(claim)
        if high is not None and interval(0, 2*span, low, high)["status"] != "reproduced":
            raise ValueError(f"Band too narrow for {claim}")


def aggregate(cells, setting, panel, metric):
    # Integer sums before differencing preserve the registered denominator.
    return np.sum([cells[setting, panel, r][metric] for r in RULES],
                  axis=0, dtype=np.int64)


def score(cells):
    comparisons = {}
    for claim, (metric, low, high, pairs) in TESTS.items():
        setting = "split" if claim == "L151" else "primary"
        sums = {p: aggregate(cells, setting, p, metric) for p in PANELS}
        parts = {}
        for pair in pairs:
            if claim == "L147":
                value = sums["A11"] - sums["S11"] - sums["A4"] + sums["S4"]
                width = 4
            else:
                left, right = pair.lstrip("*").split("-")
                value = sums[left] - sums[right]
                width = 480 if metric == "time" else 2
            if value.shape != (N,) or np.abs(value).max() > width*len(RULES)/2:
                raise ValueError((claim, pair))
            estimate = int(value.sum()) / (N*len(RULES))
            parts[pair] = interval(estimate, width, low, high)
        comparisons[claim] = dict(metric=metric, minimum=low, maximum=high,
                                  parts=parts, status=verdict([v["status"] for v in parts.values()]))
    return comparisons


def decompose(sums):
    a, b, c, d = (sums[p] for p in ("A4", "A11", "S4", "S11"))
    weight2 = b-a + d-c
    visibility2 = b-d + a-c
    selection = c - sums["R4"]
    diagonal = b - sums["R4"]
    if 2*diagonal != 2*selection + weight2 + visibility2:
        raise ValueError("Decomposition mismatch")
    if weight2 - abs(visibility2) != 2*min(b-c, d-a):
        raise ValueError("Dominance mismatch")
    denom = N * len(RULES)
    return dict(diagonal=diagonal/denom, sampling=selection/denom,
                weight=weight2/(2*denom), visibility=visibility2/(2*denom),
                dominance=min(b-c, d-a)/denom, recent_weight=(sums["R11"]-sums["R4"])/denom,
                sampling_high=(d-sums["R11"])/denom, visibility_high=(b-d)/denom)


def decomposition(cells):
    return {setting: decompose({p: int(aggregate(cells, setting, p, "hit").sum())
                                for p in PANELS}) for setting in OPENINGS}

"""Compute paired contrasts and the fifteen registered intervals."""

from math import log, sqrt

import numpy as np

from eval.feasibility import contrast_bounds
from .model import N, OPENINGS, RULES
from .schedule import PANELS

# Each pair of strings is a difference of equal-weight averages.
SPEED = ("F0 F2", "D0 D2")
OVERLAP = ("F2 D2", "F0 D0")
DIAGONALS = (("F2", "D0"), ("F0", "D2"))
# A negative threshold encodes a symmetric equivalence band.
TESTS = {
    "L153": (.08, (("F3", "S"),)),
    "L154": (.05, (SPEED,)),
    "L155": (.05, (OVERLAP,)),
    "L156": (.05, DIAGONALS),
    "L157": (-.10, (("F2 D0", "F0 D2"),)),
    "L158": (.05, (("F3", "D3"),)),
    "L159": (-.05, (("D3", "S"),)),
    "L160": (.05, (("FA FB", "DA DB"),)),
    "L161": (.05, (("FB DB", "FA DA"),)),
    "L162": (.05, DIAGONALS),
    "L163": (.10, (SPEED,)),
    "L164": (12, (SPEED[::-1],)),
    "L165": (.05, (SPEED,)),
}


def width(key):
    return {"L157": 4, "L164": 480}.get(key, 2)


def interval(estimate, span, mark):
    radius = span * sqrt(log(600)/(2*N))
    lo, hi = estimate-radius, estimate+radius
    if lo >= mark and (mark > 0 or hi <= -mark):
        status = "reproduced"
    elif hi < mark or (mark < 0 and lo > -mark):
        status = "refuted"
    else:
        status = "stated"
    return dict(estimate=estimate, lower=lo, upper=hi, status=status)


def feasibility():
    if sum(len(parts) for _, parts in TESTS.values()) != 15:
        raise ValueError("Expected fifteen comparisons")
    for key, (mark, _) in TESTS.items():
        ends = (0, width(key)/2)
        if contrast_bounds(ends, ends, abs(mark))["excluded"]:
            raise ValueError(key)
        if mark < 0 and interval(0, width(key), mark)["status"] != "reproduced":
            raise ValueError(f"Band too narrow for {key}")


def combine(states):
    if "refuted" in states:
        return "refuted"
    return "stated" if "stated" in states else "reproduced"


def score(cells):
    out = {}
    for key, (mark, pairs) in TESTS.items():
        opening = "split" if key == "L162" else "primary"
        rules = "R" if key == "L163" else RULES
        metric = {"L164": "time", "L165": "sustained"}.get(key, "hit")

        def pool(names):
            return np.sum([cells[opening, p, r][metric] for p in names.split() for r in rules],
                          axis=0, dtype=np.int64)

        parts = []
        for plus, minus in pairs:
            diff = pool(plus) - pool(minus)
            # L157 is a difference of differences, without dividing by two.
            divisor = len(rules) * (1 if key == "L157" else len(plus.split()))
            if diff.shape != (N,) or np.abs(diff).max() > divisor*width(key)/2:
                raise ValueError(key)
            parts.append(interval(int(diff.sum())/(divisor*N), width(key), mark))
        out[key] = dict(minimum=mark, maximum=-mark if mark < 0 else None,
                        parts=parts, status=combine([p["status"] for p in parts]))
    return out


def effects(x, low, high):
    a, b, c, d = (x[s+t] for s in "FD" for t in (low, high))
    speed = ((a-c)+(b-d))/2
    overlap = ((b-a)+(d-c))/2
    if abs(speed-abs(overlap)-min(b-c, a-d)) > 1e-12:
        raise ValueError("Inconsistent diagonal contrasts")
    return dict(speed_low=a-c, speed_high=b-d, overlap_fast=b-a, overlap_delayed=d-c,
                speed=speed, overlap=overlap, interaction=(b-d)-(a-c),
                advantage=speed-abs(overlap))


def factorial(totals):
    out = {}
    for opening in OPENINGS:
        x = {p: sum(totals[f"{opening}/{p}/{r}"]["hit"] for r in RULES)/(len(RULES)*N)
             for p in PANELS}
        out[opening] = dict(fixed=effects(x, "0", "2"), rotating=effects(x, "A", "B"),
                            newest_gap=x["F3"]-x["S"], window_speed=x["F3"]-x["D3"],
                            residual=x["D3"]-x["S"])
    return out

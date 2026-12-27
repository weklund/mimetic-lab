"""Paired effects, simultaneous confidence intervals and registered decisions."""

from math import log, sqrt

import numpy as np

from eval.feasibility import contrast_bounds
from .model import N, OPENINGS, RULES
from .schedule import ARMS, GRIDS

SPANS = {"A": 2, "B": 2, "D": 2, "J": 2, "I": 4}
COUNT = len(OPENINGS) * len(GRIDS) * len(RULES) * len(SPANS)
MARK = .05
BLOCKS = (
    ("primary", "P", "A", ""),
    ("primary", "P", "B", ""),
    ("primary", "P", "D", "UWT"),
    ("split", "P", "D", "UWT"),
    ("primary", "M", "D", "UWRVT"),
)


def effects(ee, el, le, ll):
    """Per-index binary indicators. Cast before adding or subtracting."""
    ee, el, le, ll = (np.asarray(x, dtype=float) for x in (ee, el, le, ll))
    debut = ((ee - le) + (el - ll))/2
    repeats = ((ee - el) + (le - ll))/2
    return dict(A=debut, B=repeats, D=repeats-debut, J=debut+repeats,
                I=(ee-le)-(el-ll))


def radius(metric):
    return SPANS[metric] * sqrt(log(2*COUNT/.05)/(2*N))


def feasibility():
    if COUNT != 150:
        raise ValueError("Changed comparison count")
    for metric, span in SPANS.items():
        ends = (0, span/2)
        if contrast_bounds(ends, ends, MARK)["excluded"]:
            raise ValueError(metric)
    if radius("D") >= MARK:
        raise ValueError("Cannot resolve equivalence")


def decide(lo, hi, equivalent):
    if equivalent:
        if lo >= -MARK and hi <= MARK:
            return "reproduced"
        return "refuted" if hi < -MARK or lo > MARK else "stated"
    if lo >= MARK:
        return "reproduced"
    return "refuted" if hi < MARK else "stated"


def score(hits):
    intervals, claims = {}, {}
    for opening in OPENINGS:
        for grid in GRIDS:
            for rule in RULES:
                rows = [hits[opening, grid+arm, rule] for arm in ARMS]
                for metric, delta in effects(*rows).items():
                    if delta.shape != (N,) or np.max(np.abs(delta)) > SPANS[metric]/2:
                        raise ValueError("Outside registered support")
                    mean = float(delta.mean())
                    margin = radius(metric)
                    key = f"{opening}/{grid}/{rule}/{metric}"
                    intervals[key] = dict(estimate=mean, lower=mean-margin, upper=mean+margin)
    for opening, grid, metric, band_rules in BLOCKS:
        for rule in RULES:
            key = f"{opening}/{grid}/{rule}/{metric}"
            row = intervals[key]
            band = rule in band_rules
            claims[f"L{166+len(claims)}"] = dict(
                key=key, criterion="equivalence" if band else "minimum", mark=MARK,
                status=decide(row["lower"], row["upper"], band),
            )
    return intervals, claims

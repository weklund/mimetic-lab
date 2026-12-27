"""Use integer event counts to average paired rows over matched strata."""

from math import log, sqrt

import numpy as np

from eval.feasibility import contrast_bounds
from .model import N, OPENINGS, RULES
from .schedule import PAIRS

COUNT = len(RULES)*len(OPENINGS)*(len(PAIRS)+2)*2
UNIT = sqrt(log(2*COUNT/.05)/(2*N))
FOCUS = "1569-1389"


def feasibility():
    if COUNT != 1240 or 2*UNIT >= .05:
        raise ValueError("Wrong number or precision of intervals")
    for mark in (.05, .10):
        if contrast_bounds((0, 1), (0, 1), mark)["excluded"]:
            raise ValueError(mark)


def interval(mean, span):
    return dict(estimate=mean, lower=mean-span*UNIT, upper=mean+span*UNIT)


def measures(gains, losses, denominator):
    return dict(D=interval((gains-losses)/denominator, 2),
                Q=interval((gains+losses)/denominator, 1))


def compare(narrow, wide):
    if narrow.dtype != bool or wide.dtype != bool or wide.shape != narrow.shape:
        raise ValueError("Expected paired hit indicators")
    gain = int(np.count_nonzero(narrow & ~wide))
    loss = int(np.count_nonzero(wide & ~narrow))
    n, w = int(narrow.sum()), int(wide.sum())
    if not abs(n-w) <= gain+loss <= min(n+w, 2*len(narrow)-n-w):
        raise ValueError("Invalid switch counts")
    return gain, loss


def summarize(hits):
    out = {}
    for p in PAIRS:
        gain, loss = compare(hits[p.narrow], hits[p.wide])
        out[p.key] = dict(gained=gain, lost=loss, **measures(gain, loss, N))
    for name, weights in (("mean", [p.units for p in PAIRS]),
                          ("filtered", [int(p.keep) for p in PAIRS])):
        gains, losses = (sum(w*out[p.key][k] for p, w in zip(PAIRS, weights, strict=True))
                         for k in ("gained", "lost"))
        out[name] = measures(gains, losses, N*sum(weights))
    return out


def decide(row, lower, upper):
    if row["lower"] >= lower and row["upper"] <= upper:
        return "reproduced"
    if row["upper"] < lower or row["lower"] > upper:
        return "refuted"
    return "stated"


def combine(parts):
    if not parts:
        raise ValueError("Missing decisions")
    if "refuted" in parts:
        return "refuted"
    return "stated" if "stated" in parts else "reproduced"


def score(rule, effects):
    scopes = [[FOCUS], ["mean"], [p.key for p in PAIRS],
              [p.key for p in PAIRS if p.keep], ["mean"]]
    claims = {}
    for block, keys in enumerate(scopes):
        metric, bounds = "D", (-.05, .05)
        if block == 4:
            metric = "Q"
            bounds = (.10, float("inf")) if rule in "RV" else (float("-inf"), .05)
        parts = [decide(effects[o][k][metric], *bounds) for o in OPENINGS for k in keys]
        claims[f"L{191+5*block+RULES.index(rule)}"] = dict(
            status=combine(parts), components=len(parts), passed=parts.count("reproduced"),
            failed=parts.count("refuted"), unresolved=parts.count("stated"))
    return claims

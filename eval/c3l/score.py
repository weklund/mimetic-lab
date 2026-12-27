"""Registered paired contrasts. Local intervals enter the family but never a decision."""

from math import log, sqrt

from eval.c3i.score import decision
from eval.feasibility import contrast_bounds
from .model import N, ROUTES, RULES

METRICS = ("Early", "Loss", "Redirect", "Unsettled", "Alignment", "Second", "Ever", "Balance")


def comparisons():
    for side, blank, flip in [("A", "ZK", "RK"), ("B", "KZ", "KR")]:
        yield "Early", side, blank, flip, "early"
        yield "Loss", side, blank, flip, "original"
        yield "Redirect", side, flip, blank, "alternative"
        yield "Unsettled", side, flip, blank, "neither"
        yield "Second", side, "RR", flip, "alternative"
        yield "Ever", side, flip, "KK", "ever"
        yield "Balance", side, flip, "ZZ", "original"
    yield "Alignment", "B-A", "KR", "RK", "alternative"


COUNT = len(tuple(comparisons()))*len(ROUTES)*len(RULES)
RADIUS = sqrt(2*log(2*COUNT/.05)/N)


def feasibility():
    bounds = contrast_bounds((0, 1), (0, 1), .05)
    if (COUNT != 225 or RADIUS >= .05 or bounds["excluded"]
            or (bounds["lower"], bounds["upper"]) != (-1, 1)):
        raise ValueError("Support or precision")


def differences(route, arms):
    rows = []
    for metric, side, treatment, control, field in comparisons():
        x = arms[treatment][field].astype("i1") - arms[control][field]
        d = float(x.mean())
        rows.append(dict(metric=metric, side=side, route=route, treatment=treatment,
                         control=control, field=field, estimate=d, lower=d-RADIUS, upper=d+RADIUS))
    for side in "AB":
        v = {r["metric"]: r["estimate"] for r in rows if r["side"] == side}
        if v["Loss"] != v["Redirect"] + v["Unsettled"]:
            raise ValueError("First return decomposition")
    return rows


def score(rule, effects):
    result = {}
    for i, key in enumerate(METRICS):
        rows = [r for r in effects if r["metric"] == key and r["route"] != "0000"]
        sides = ("B-A",) if key == "Alignment" else ("A", "B")
        required = sorted((r, s) for r in ROUTES[1:] for s in sides)
        if sorted((r["route"], r["side"]) for r in rows) != required:
            raise ValueError("Missing or duplicate connected test")
        result[f"L{322 + 5*i + RULES.index(rule)}"] = decision(rows, key == "Balance")
    return result

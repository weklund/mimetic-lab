"""Twenty-six paired differences per route and eleven conjunctive decisions per rule."""

from math import log, sqrt

from eval.feasibility import contrast_bounds
from .model import DEN, FIELDS, N, ROUTES, RULES

METRICS = ("Impact", "Fade", "RepeatZ", "RepeatR", "Tail", "TogetherZ",
           "TogetherR", "Withdraw", "Switch", "Support", "Redirect")
EQUIVALENCE = {"Fade", "Tail"}
CAP = {"Switch", "Support"}


def comparisons():
    for g in "AB":
        yield "Impact", "E", g+"R", g+"Z"
        yield "Fade", "L", g+"R", g+"Z"
        for x in "ZR":
            for prefix in ("", "L"):
                yield "Repeat"+x, "P", "P"+g+x, prefix+g+x
            yield "Tail", "L", "P"+g+x, "L"+g+x
    for x in "ZR":
        yield "Together"+x, "P", "S"+x, "I"+x
    for h in "SI":
        yield "Withdraw", "O", "K", h+"Z"
        yield "Switch", "M", h+"Z", "K"
        yield "Support", "S", h+"Z", "K"
        yield "Redirect", "M", h+"R", h+"Z"


COUNT = len(tuple(comparisons()))*len(ROUTES)*len(RULES)
RADIUS = sqrt(2*log(2*COUNT/.05)/N)


def feasibility():
    bounds = contrast_bounds((0, 1), (0, 1), .05)
    if (COUNT != 390 or RADIUS >= .05 or bounds["excluded"]
            or (bounds["lower"], bounds["upper"]) != (-1, 1)):
        raise ValueError("Registered support or precision")


def differences(route, records):
    rows = []
    for key, field, a, b in comparisons():
        i = FIELDS.index(field)
        delta = records[a][:, i].astype("i2") - records[b][:, i]
        d = int(delta.sum())/(len(delta)*DEN[field])
        rows.append(dict(metric=key, route=route, field=field, treatment=a, control=b,
                         estimate=d, lower=d-RADIUS, upper=d+RADIUS))
    return rows


def verdict(metric, rows):
    if metric in EQUIVALENCE:
        lo, hi = -.05, .05
    elif metric in CAP:
        lo, hi = -float("inf"), .05
    else:
        lo, hi = .05, float("inf")
    if not rows:
        raise ValueError("No comparisons")
    if any(r["upper"] < lo or r["lower"] > hi for r in rows):
        return "refuted"
    if all(r["lower"] >= lo and r["upper"] <= hi for r in rows):
        return "reproduced"
    return "stated"


def score(rule, effects):
    required = sorted((route, *spec) for route in ROUTES for spec in comparisons())
    actual = sorted((r["route"], r["metric"], r["field"], r["treatment"], r["control"])
                    for r in effects)
    if actual != required:
        raise ValueError("Missing or duplicate comparison")
    out = {}
    for j, metric in enumerate(METRICS):
        selected = [r for r in effects if r["metric"] == metric and r["route"] != "0000"]
        out[f"L{362+5*j+RULES.index(rule)}"] = verdict(metric, selected)
    return out

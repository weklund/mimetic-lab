"""Preregistered C3j contrasts, uncertainty and decisions."""

from math import log, sqrt

from eval.c3i.routes import LOCAL, MATCHED, REACH, TWIST
from eval.c3i.score import decision
from eval.feasibility import contrast_bounds
from .model import ENVIRONMENTS, N, OPENINGS, RULES

ONE = ("0001", "0010", "0100", "1000")
COUNT = (8*len(ENVIRONMENTS)+3)*len(OPENINGS)*len(RULES)
RADIUS = sqrt(2*log(2*COUNT/.05)/N)
PREDICTIONS = ("shared.Matched", "independent.Matched", "opposing.Matched",
               "opposing.Pressure", "opposing.Sustained", "opposing.Opposition",
               "opposing.Mixing", "opposing.Reach", "MatchedLoss", "Interaction")


def feasibility():
    if COUNT != 405 or 2*RADIUS >= .05:
        raise ValueError("Check registered precision")
    for support in ((0, 1), (-1, 1)):
        if contrast_bounds(support, support, .05)["excluded"]:
            raise ValueError("Minimum outside support")


def estimate(cells, n=N):
    def rate(env, routes, field="hit"):
        return sum(cells[env][r][field] for r in routes)/(n*len(routes))

    values = {}
    for env in ENVIRONMENTS:
        local = rate(env, [LOCAL])
        matched = rate(env, MATCHED)
        mixed = rate(env, [TWIST])
        values[env+".One"] = rate(env, ONE)-local
        values[env+".Matched"] = matched-local
        values[env+".Pressure"] = matched-rate(env, ["O"])
        for key in ("Sustained", "Terminal"):
            values[env+"."+key] = rate(env, MATCHED, key.lower())-rate(env, [LOCAL], key.lower())
        values[env+".Opposition"] = rate(env, [LOCAL], "opposed")-rate(env, MATCHED, "opposed")
        values[env+".Mixing"] = mixed-local
        values[env+".Reach"] = rate(env, REACH)-mixed
    for label, routes in (("LocalLoss", [LOCAL]), ("MatchedLoss", MATCHED)):
        values[label] = rate("shared", routes)-rate("opposing", routes)
    values["Interaction"] = values["LocalLoss"]-values["MatchedLoss"]
    result = {}
    for key, v in values.items():
        span = 2 if key == "Interaction" else 1
        if abs(v) > span:
            raise ValueError(key)
        result[key] = dict(estimate=v, lower=v-span*RADIUS, upper=v+span*RADIUS)
    return result


def claims(rule, effects):
    return {f"L{246+5*j+RULES.index(rule)}": dict(
        metric=key, status=decision([effects[o][key] for o in OPENINGS[:2]], key == "MatchedLoss"))
        for j, key in enumerate(PREDICTIONS)}

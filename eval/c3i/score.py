"""Registered C3i differences and simultaneous decisions."""

from math import log, sqrt

from eval.feasibility import contrast_bounds
from .model import N, OPENINGS, RULES
from .routes import LOCAL, MATCHED, REACH, ROUTES, TWIST

COUNTS = {k: tuple(s for s in ROUTES if s != TWIST and s.count("1") == k)
          for k in range(1, 5)}
MEANS = {1: "One", 2: "Two", 3: "Three", 4: "1111"}
COUNT = 22*len(OPENINGS)*len(RULES)
RADIUS = 2*sqrt(log(2*COUNT/.05)/(2*N))


def feasibility():
    if COUNT != 330 or RADIUS >= .05 or contrast_bounds((0, 1), (0, 1), .05)["excluded"]:
        raise ValueError("Registered precision or support changed")


def estimate(cells):
    # All schedules use the same N rows. Taking means commutes with subtracting
    # paired hit indicators. The radius uses N worlds regardless of arm count.
    def mean(routes, field="hit"):
        return sum(cells[r][field] for r in routes)/(len(routes)*N)
    base = mean([LOCAL])
    values = {p: mean([p])-base for p in ROUTES if p != LOCAL}
    values.update({MEANS[k]: mean(COUNTS[k])-base for k in (1, 2, 3)})
    values["Matched"] = mean(MATCHED)-base
    values["Reach"] = mean(REACH)-mean([TWIST])
    values["Opposition"] = mean([LOCAL], "opposed")-mean(MATCHED, "opposed")
    values["Extra"] = mean(["1111"])-mean(COUNTS[1])
    if len(values) != 22 or any(abs(x) > 1 for x in values.values()):
        raise ValueError("Invalid contrasts")
    return {k: dict(estimate=x, lower=x-RADIUS, upper=x+RADIUS) for k, x in values.items()}


def decision(rows, equivalent):
    if not rows:
        raise ValueError("Empty decision")
    if equivalent:
        if any(r["lower"] > .05 or r["upper"] < -.05 for r in rows):
            return "refuted"
        if all(r["lower"] >= -.05 and r["upper"] <= .05 for r in rows):
            return "reproduced"
    else:
        if any(r["upper"] < .05 for r in rows):
            return "refuted"
        if all(r["lower"] >= .05 for r in rows):
            return "reproduced"
    return "stated"


def claims(rule, effects):
    results = {}
    for j, key in enumerate(("One", "Matched", "Reach", "Opposition", "Matched", "Extra")):
        openings = ["opposed"] if j == 4 else ["primary", "split"]
        rows = [effects[o][key] for o in openings]
        results[f"L{216+5*j+RULES.index(rule)}"] = dict(
            metric=key, openings=openings, status=decision(rows, j == 5))
    return results


def minimum(effects, every):
    for k in range(1, 5):
        keys = COUNTS[k] if every else [MEANS[k]]
        if all(effects[o][key]["lower"] >= .05 for o in OPENINGS[:2] for key in keys):
            return k
    return None

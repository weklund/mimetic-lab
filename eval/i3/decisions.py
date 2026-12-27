"""Population predictions and descriptive grid crossings, before rounding."""

from itertools import product

import numpy as np

from eval.i2.exact import require
from eval.i2.transfer import ARMS, RESPONSES, ROUTES

from .model import DELIVERY, GRID, POLICIES

EPS = 1e-8


def crossings(values):
    passed = np.asarray(values)-EPS >= .8
    first = np.flatnonzero(passed)
    sustained = np.flatnonzero(np.logical_and.accumulate(passed[::-1])[::-1])
    return tuple(int(x[0]) if len(x) else None for x in (first, sustained))


def thresholds(curves):
    rows = []
    for policy, delivery in product(POLICIES, DELIVERY):
        settings = {key: np.array([r["power"] for r in val[policy, delivery]])
                    for key, val in curves.items()}
        for rule in RESPONSES:
            settings[rule, "all", "all"] = np.min(
                [settings[rule, route, arm] for route in ROUTES for arm in ARMS], axis=0)
        settings["all", "all", "all"] = np.min(
            [settings[r, "all", "all"] for r in RESPONSES], axis=0)
        for (rule, route, arm), rates in settings.items():
            first, sustained = crossings(rates)
            rows.append(dict(rule=rule, route=route, arm=arm, policy=policy,
                             delivery=delivery, first=first, sustained=sustained))
    return rows


def status(worst, bound, allowance):
    if worst-allowance >= bound:
        return "reproduced"
    if worst+allowance < bound:
        return "refuted"
    return "stated"


def decisions(curves, doubled):
    tests = (("uniform", .8, EPS), ("advantage", .05, 2*EPS),
             ("guard", -.01, 2*EPS), ("half", .8, EPS), ("double", .8, EPS))
    rows = []
    for test, bound, allowance in tests:
        for rule in RESPONSES:
            cases = []
            for route, arm in product(ROUTES, ARMS):
                key = rule, route, arm
                grid = curves[key]

                def rate(policy, p, delivery=100):
                    return grid[policy, delivery][p]["power"]

                if test == "uniform":
                    cases.append((rate("uniform", 10), route, arm, "uniform", 10))
                elif test == "advantage":
                    a, b = ("strong", "close") if rule == "V" else ("close", "strong")
                    cases.append((rate(a, 10)-rate(b, 10), route, arm, a+"-"+b, 10))
                elif test == "guard":
                    natural = rate("uniform", 0)
                    cases.extend((rate(policy, p)-natural, route, arm, policy, int(p))
                                 for policy in POLICIES for p in GRID[1:])
                elif test == "half":
                    cases.append((rate("uniform", 25, 50), route, arm, "uniform", 25))
                else:
                    cases.append((doubled[key]["power"], route, arm, "natural", 0))
            worst, route, arm, policy, p = min(cases)
            require(len(cases) == (2400 if test == "guard" else 8), test)
            rows.append(dict(claim=f"L{662+len(rows)}", test=test, rule=rule,
                             bound=bound, worst=worst, route=route, arm=arm,
                             policy=policy, percent=p, comparisons=len(cases),
                             status=status(worst, bound, allowance)))
    return rows

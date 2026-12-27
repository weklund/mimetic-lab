"""C3o paired target balance, late division and first exposed ballots."""

from math import log, sqrt

from eval.feasibility import contrast_bounds
from .model import N, ROUTES, RULES

# Depth 0 is natural and H is the hidden-position intervention.
TESTS = (("0", "E", "min"), ("0", "L", "min"), ("0", "D", "eq")) + tuple(
    (str(k), "L", mode) for mode in ("min", "eq") for k in range(1, 5)) + (
    ("H", "B", "min"), ("H", "E", "min"), ("H", "L", "min"), ("H", "D", "eq"))
DEN = dict(E=24, L=24, D=12, B=2)


def pairs():
    yield "0", "P", "L"
    for k in range(1, 6):
        yield str(k), "P"+str(k), "L"
        yield str(k), "P", "L"+str(k)
    yield "H", "HA", "HO"


def grid():
    for depth, a, b in pairs():
        for field in ("ELDB" if depth == "H" else "ELD"):
            yield depth, a, b, field


COUNT = len(tuple(grid()))*2*len(ROUTES)*len(RULES)
H = log(4*COUNT/.05)


def radius(var, n):
    return sqrt(2*var*H/n)+14*H/(3*(n-1))


def feasibility():
    for bounds in ((-.5, .5), (0., 1.)):
        test = contrast_bounds(bounds, bounds, .01)
        if (test["lower"], test["upper"]) != (-1., 1.) or test["excluded"]:
            raise ValueError("Support")
    if COUNT != 1110 or radius(N/(N-1), N) >= .0096:
        raise ValueError("Precision")


def outcomes(rows):
    ea, eo, la, lo, b = rows.astype("i2").T
    return dict(E=ea-eo, L=la-lo, D=12-la-lo, B=b)


def differences(route, voter, sample):
    data = {arm: outcomes(rows) for arm, rows in sample.items()}
    for depth, a, b, f in grid():
        d = (data[a][f]-data[b][f]).astype("i8")
        n = len(d)
        total, squares = int(d.sum()), int(d@d)
        if depth == "5" and squares:
            raise ValueError("Full state mismatch")
        mean = total/(n*DEN[f])
        var = (n*squares-total**2)/(n*(n-1)*DEN[f]**2)
        w = radius(var, n)
        yield dict(route=route, voter=voter, depth=depth, treatment=a, control=b, field=f,
                   total=total, squares=squares, estimate=mean, variance=var,
                   lower=mean-w, upper=mean+w)


def verdict(mode, rows):
    if not rows:
        raise ValueError("No evidence")
    a, b = {"min": (.01, float("inf")), "eq": (-.01, .01)}[mode]
    if all(e["lower"] >= a and e["upper"] <= b for e in rows):
        return "reproduced"
    if any(e["lower"] > b or e["upper"] < a for e in rows):
        return "refuted"
    return "stated"


def score(rule, effects):
    expected = sorted((r, v, *k) for r in ROUTES for v in "AB" for k in grid())
    keys = ("route", "voter", "depth", "treatment", "control", "field")
    if sorted(tuple(e[k] for k in keys) for e in effects) != expected:
        raise ValueError("Missing or duplicate contrast")
    claims = {}
    for j, (depth, field, mode) in enumerate(TESTS):
        rows = [e for e in effects if e["route"] != "0000" and
                (e["depth"], e["field"]) == (depth, field)]
        claims["L"+str(483+5*j+RULES.index(rule))] = verdict(mode, rows)
    return claims

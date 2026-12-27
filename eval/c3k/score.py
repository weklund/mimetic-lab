"""C3k conditional binomial decisions, one observation per eligible world."""

from math import ceil, fsum

from eval.feasibility import contrast_bounds
from .model import MATCHED, N, OPENINGS, RULES

METRICS = {
    "Survival": ("survived", "entered", .50),
    "Departure": ("conflict", "solo", .55),
    "Reversal": ("conflict_reversal", "reversal", .55),
    "Return": ("returned", "broke", .50),
    "Same": ("same", "returned", .55),
}
CELLS = tuple(f"{o}/{r}" for o in OPENINGS[:2] for r in MATCHED)
TESTS = len(RULES)*len(CELLS)*len(METRICS)
TAIL = .05/(2*TESTS)


def upper_tail(k, n, p):
    """P(X >= k), normalized at the mode to avoid factorial overflow."""
    mode = min(n, int((n+1)*p))
    odds = p/(1-p)
    left, right = [], []
    weight = 1.
    for i in range(mode, 0, -1):
        weight *= i/((n-i+1)*odds)
        left.append(weight)
        if weight < 1e-30:
            break
    weight = 1.
    for i in range(mode, n):
        weight *= (n-i)*odds/(i+1)
        right.append(weight)
        if weight < 1e-30:
            break
    weights = left[::-1]+[1.]+right
    return fsum(weights[max(0, k-mode+len(left)):])/fsum(weights)


def lower(k, n):
    if k == 0:
        return 0.
    if k == n:
        return TAIL**(1/n)
    lo, hi = 0., 1.
    for _ in range(52):
        p = (lo+hi)/2
        if upper_tail(k, n, p) < TAIL:
            lo = p
        else:
            hi = p
    return (lo+hi)/2


def interval(k, n):
    if not 0 <= k <= n:
        raise ValueError((k, n))
    return dict(k=k, n=n, estimate=k/n if n else None, lower=lower(k, n), upper=1-lower(n-k, n))


def feasibility():
    if TESTS != 100:
        raise ValueError("Unexpected comparison count")
    for threshold in (.50, .55):
        if contrast_bounds((0, 1), (0,), threshold)["excluded"]:
            raise ValueError("Outside support")
        if interval(ceil(.60*N), N)["lower"] < threshold or interval(int(.40*N), N)["upper"] >= threshold:
            raise ValueError("Insufficient full-cohort precision")


def decide(rows, minimum):
    if any(v["upper"] < minimum for v in rows):
        return "refuted"
    if rows and all(v["lower"] >= minimum for v in rows):
        return "reproduced"
    return "stated"


def score(rule, cells):
    results = {}
    for j, (metric, (success, eligible, minimum)) in enumerate(METRICS.items()):
        rows = {}
        for label in CELLS:
            o, route = label.split("/")
            cell = cells[o]["opposing"][route]
            rows[label] = interval(cell[success], cell[eligible])
        results[f"L{296+5*j+RULES.index(rule)}"] = dict(
            metric=metric, minimum=minimum, cells=rows, status=decide(list(rows.values()), minimum))
    return results

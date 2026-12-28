"""Post-review arithmetic, separate from the registered M6g decisions."""

from fractions import Fraction as Q
from itertools import product

from .exact import choice
from .screen import GATES, ROOT, classify, read, recommend


def equivalence(n):
    same = extra = nonuniform = 0
    for v, a in product(product((0, 1), repeat=n), repeat=2):
        p = choice(v)
        if p == choice(a):
            same += v == a
            extra += v != a
            nonuniform += 0 in p
    # Each V,A pair appears with every possible D and W.
    dw = 4**n
    return same*dw, extra*dw, (same+extra)*dw, nonuniform*dw


def best_case(resolve, release):
    def rating(value):
        return "Y" if resolve and value == "?" else value

    routes = {}
    for row in read(ROOT/"ratings.csv"):
        hold = row["quarantine"] == "yes" and not release
        routes[row["route"]] = classify([rating(row[g]) for g in GATES], hold)
    proposals = read(ROOT/"requirements.csv")
    common, audience = ([rating(r["rating"]) for r in proposals if r["proposal"] == key]
                        for key in ("P1", "audience"))
    return recommend(routes.values(), common, audience), [k for k in routes if routes[k] == "eligible"]


def excess_bounds(events):
    """Equal event weights. Entries are selected flag, total size, known marked, unknown."""
    lower = upper = Q(0)
    for y, n, k, m in events:
        lower += y-Q(k+m, n)
        upper += y-Q(k, n)
    return lower/len(events), upper/len(events)


def check():
    body = (ROOT.parent/"models"/"m6g.md").read_text(encoding="utf-8")
    results = [equivalence(n) for n in (2, 3, 4)]
    for label, row in zip(("2", "3", "4", "Total"),
                          results+[tuple(map(sum, zip(*results)))], strict=True):
        if "| "+label+" | "+" | ".join(f"{x:,}" for x in row)+" |" not in body:
            raise ValueError("equivalence table "+label)
    for resolve, release in product((False, True), repeat=2):
        decision, routes = best_case(resolve, release)
        fields = ["Favorable" if resolve else "Unknown", "Lifted" if release else "Kept",
                  ", ".join(routes) or "none", decision]
        if "| "+" | ".join(fields)+" |" not in body:
            raise ValueError("sensitivity table "+str(fields))
    cases = ((1, 3, 1, 1), (0, 5, 1, 2))
    values = [(1-Q(1+x, 3)-Q(1+y, 5))/2 for x,y in product(range(2), range(3))]
    if excess_bounds(cases) != (min(values), max(values)) or (min(values), max(values)) != (-Q(2,15), Q(7,30)):
        raise ValueError("unequal-size illustration")

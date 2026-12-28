"""M6i. Direct binary assignments versus person coefficients on artificial rosters."""

import csv
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UNIT = 360  # Any size 1..6 divides 60. Every weight denominator divides 6.
WEIGHTS = ((F(1, 2), F(1, 2)), (F(1, 3), F(2, 3)), (1, 0), (2, 1), (0, 0))
OBSERVED = tuple((y, r, k) for r in (1, 2) for y in (0, 1) for k in range(y, r+y))
PAIR = ((1, 1, 1), (0, 1, 0))


def units(value):
    scaled = value * UNIT
    if scaled.denominator != 1:
        raise ValueError("inexact score scaling")
    return scaled.numerator


def subsets(items):
    for size in range(len(items) + 1):
        yield from map(frozenset, combinations(items, size))


def rosters(m):
    for membership in product((1, 2, 3), repeat=m):
        yield tuple(frozenset(chr(65+i) for i, code in enumerate(membership) if code & bit)
                    for bit in (1, 2))


@cache
def event_scores(observed, hidden, weight):
    y, r, k = observed
    n = r + hidden
    return tuple(units(weight * (y - F(k + x, n))) for x in range(hidden + 1))


def direct(obs, groups, weights):
    """Enumerate each event's slots independently, then each identity once."""
    left, right = groups
    a, b = (event_scores(e, len(g), w) for e, g, w in zip(obs, groups, weights, strict=True))
    slots = {a[sum(x)] + b[sum(y)]
             for x, y in product(product((0, 1), repeat=len(left)),
                                 product((0, 1), repeat=len(right)))}
    linked = {s: a[len(s & left)] + b[len(s & right)] for s in subsets(sorted(left | right))}
    return slots, linked


def regroup(obs, groups, weights):
    """Compute the intercept and aggregate contributions without any completions."""
    base, cost = 0, {}
    for (y, r, k), g, w in zip(obs, groups, weights, strict=True):
        step = units(F(w, r + len(g)))
        base += units(w * y) - step * k
        for name in g:
            cost[name] = cost.get(name, 0) + step
    return base, cost


def bounds(scores):
    return (min(scores), max(scores)) if scores else None


def width(interval):
    lo, hi = interval
    return hi - lo


def signs(values, interval):
    lo, hi = interval
    return (all(v > 0 for v in values) == (lo > 0)
            and all(v < 0 for v in values) == (hi < 0)
            and (any(v < 0 for v in values) and any(v > 0 for v in values)) == (lo < 0 < hi))


def pin(scores, person, marked):
    return bounds([z for s, z in scores.items() if (person in s) == marked])


def check_free(slots, scores, base, cost):
    values = set(scores.values())
    lo, hi = bounds(slots)
    if not (values <= slots and bounds(values) == (lo, hi) == (base - sum(cost.values()), base)
            and all(z == base - sum(cost[p] for p in s) for s, z in scores.items())):
        return False
    for p, step in cost.items():
        for bit in (0, 1):
            interval = pin(scores, p, bit)
            if (interval != (lo + (1-bit)*step, hi - bit*step)
                    or hi - lo - width(interval) != step):
                return False
    return True


def check_quota(family, base, cost, q):
    """Compare every optimizer, including ties, with the pairwise ranking rule."""
    ordered = sorted(cost.values())
    lo = base - sum(ordered[len(cost)-q:])
    hi = base - sum(ordered[:q])
    if not (bounds(family.values()) == (lo, hi) and signs(family.values(), (lo, hi))
            and (lo == hi) == (q in (0, len(cost)) or len(set(ordered)) == 1)):
        return False
    for s, z in family.items():
        outside = cost.keys() - s
        top = all(cost[p] >= cost[j] for p in s for j in outside)
        bottom = all(cost[p] <= cost[j] for p in s for j in outside)
        if (z == lo) != top or (z == hi) != bottom:
            return False
    return True


def grid(failures):
    free, quotas = [], []
    for m in range(5):
        cases = lost = reveals = assignments = errors = 0
        rows = [dict(m=m, q=q, cases=0, narrower=0, point=0, lost_both=0, errors=0)
                for q in range(m + 1)]
        for groups, obs, weights in product(rosters(m), product(OBSERVED, repeat=2), WEIGHTS):
            slots, scores = direct(obs, groups, weights)
            base, cost = regroup(obs, groups, weights)
            cases += 1
            assignments += len(scores)
            reveals += 2 * m
            lost += set(scores.values()) < slots
            if not check_free(slots, scores, base, cost):
                failures.append(("L925", m, cases))
                errors += 1
            lo, hi = bounds(scores.values())
            for q, row in enumerate(rows):
                family = {s: z for s, z in scores.items() if len(s) == q}
                a, b = bounds(family.values())
                row["cases"] += 1
                row["narrower"] += b-a < hi-lo
                row["point"] += a == b
                row["lost_both"] += lo < 0 < hi and not a < 0 < b
                if not check_quota(family, base, cost, q):
                    failures.append(("L926", m, cases, q))
                    row["errors"] += 1
        free.append(dict(m=m, cases=cases, assignments=assignments, reveals=reveals,
                         lost_values=lost, errors=errors))
        quotas.extend(rows)
    if sum(r["cases"] for r in free) != 21780:
        failures.append(("L925", "coverage"))
    if sum(r["cases"] for r in quotas) != 98460:
        failures.append(("L926", "coverage"))
    return free, quotas


def example(label, scores):
    def show(s):
        return "".join(sorted(s)) or "-"
    row = dict(case=label, assignments=" ".join(show(s) for s in scores) or "infeasible")
    interval = bounds(scores.values())
    lo, hi, gap = ("", "", "") if interval is None else (
        F(interval[0], UNIT), F(interval[1], UNIT), F(width(interval), UNIT))
    return dict(**row, lower=lo, upper=hi, width=gap)


def survival(cost, family):
    """L921. Only positive coefficients must be fixed at an extreme."""
    positive = frozenset(p for p in cost if cost[p] > 0)
    return (any(positive <= s for s in family),
            any(positive.isdisjoint(s) for s in family))


def overlap(failures):
    groups = frozenset("AB"), frozenset("AC")
    _, scores = direct(PAIR, groups, WEIGHTS[0])
    base, cost = regroup(PAIR, groups, WEIGHTS[0])
    lo, hi = bounds(scores.values())
    rows = [dict(size=k, families=0, infeasible=0, lower_survives=0,
                 upper_survives=0, deletions=0, errors=0) for k in range(9)]
    for index, family in enumerate(subsets(scores)):
        row = rows[len(family)]
        row["families"] += 1
        vals = [scores[s] for s in family]
        interval = bounds(vals)
        if not family:
            row["infeasible"] += int(interval is None)
            if interval is not None:
                failures.append(("L927", "empty"))
                row["errors"] += 1
            continue
        a, b = interval
        predicted = bounds([base - sum(cost[p] for p in s) for s in family])
        ok = (predicted == interval and signs(vals, predicted)
              and (a == lo, b == hi) == survival(cost, family))
        row["lower_survives"] += a == lo
        row["upper_survives"] += b == hi
        if len(family) > 1:
            for removed in family:
                x, y = bounds([scores[s] for s in family if s != removed])
                row["deletions"] += 1
                ok = ok and a <= x <= y <= b
        if not ok:
            failures.append(("L927", "family", index))
            row["errors"] += 1
    local = {s: z for s, z in scores.items() if all(len(s & g) == 1 for g in groups)}
    conflict = {s: z for s, z in local.items() if len(s) == 3}
    if not (len(scores) == 8 and sum(r["families"] for r in rows) == 256
            and sum(r["deletions"] for r in rows) == 1016
            and local == {frozenset("A"): 0, frozenset("BC"): 0}
            and bounds(conflict.values()) is None):
        failures.append(("L927", "local constraints or coverage"))
    examples = [example("overlap free", scores)]
    for q in range(4):
        examples.append(example(f"overlap q={q}", {s: z for s, z in scores.items() if len(s) == q}))
    examples.extend([example("one per event", local), example("one per event and q=3", conflict)])
    return rows, examples


def original(failures):
    a, b = frozenset("A"), frozenset("B")
    _, distinct = direct(PAIR, (a, b), WEIGHTS[0])
    _, linked = direct(PAIR, (a, a), WEIGHTS[0])
    quota = {s: z for s, z in distinct.items() if len(s) == 1}
    with (ROOT.parent / "m6g" / "completions.csv").open(encoding="utf-8", newline="") as f:
        old = list(csv.DictReader(f))
    reference = {(int(r["unselected_first"]), int(r["unselected_second"])): F(r["excess"])
                 for r in old}
    pair = {(int("A" in s), int("B" in s)): F(z, UNIT) for s, z in distinct.items()}
    if not (len(old) == len(pair) == 4 and pair == reference
            and set(linked.values()) == {-UNIT//4, UNIT//4}
            and bounds(linked.values()) == bounds(distinct.values())
            and len(quota) == 2 and set(quota.values()) == {0}):
        failures.append(("L928", "L906"))
    examples = [example("L906", distinct), example("L906 linked", linked),
                example("L906 distinct q=1", quota)]
    _, weighted = direct(PAIR, (a, b), (1, 0))
    for label, before, gain in (("free", weighted, 0),
                                ("q=1", {s: v for s, v in weighted.items() if len(s) == 1}, UNIT//2)):
        examples.append(example("zero weight " + label, before))
        for bit in (0, 1):
            after = {s: v for s, v in before.items() if ("B" in s) == bit}
            examples.append(example(f"zero weight {label} B={bit}", after))
            if not after or width(bounds(before.values())) - width(bounds(after.values())) != gain:
                failures.append(("L929", label, bit))
    return examples


def evaluate():
    failures = []
    free, quotas = grid(failures)
    families, examples = overlap(failures)
    examples.extend(original(failures))
    verdicts = []
    for i in range(925, 930):
        key = f"L{i}"
        misses = [" ".join(map(str, info)) for claim, *info in failures if claim == key]
        verdicts.append(dict(claim=key, status="refuted" if misses else "reproduced",
                             errors=len(misses), details=" / ".join(misses) or "-"))
    return {"linkage.csv": free, "quotas.csv": quotas, "families.csv": families,
            "examples.csv": examples, "verdicts.csv": verdicts}

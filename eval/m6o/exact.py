"""Replay the registered mask grid, budgets and failure witnesses."""

from collections import Counter
from fractions import Fraction as F
from functools import cache
from math import ceil
from pathlib import Path

from .choice import (CELLS, COLUMNS, FULL_LOSS, GRID, PAIRS, PRIMARY, ROWS, STRESS,
                     TESTS, comparisons, families, hidden_error, labels, optimize,
                     remaining_loss)
from .power import budget, tail

ROOT = Path(__file__).resolve().parent
CLAIMS = tuple(f"L{i}" for i in range(977, 984))


def require(failures, claim, condition, witness):
    if not condition:
        failures.setdefault(claim, witness)


@cache
def grid(extremes):
    clean = optimize(extremes)
    return [(s, e, result, result.gap == max(0, (1 - e) * s * clean.gap - e))
            for s, e in GRID for result in [optimize(extremes, s, e)]]


def allocation(result):
    if not result.gap:
        return "none", "-"
    return budget(result.p0, result.p1) or (">2000", "-")


def budget_rows(endpoints):
    for p0, p1 in sorted(endpoints):
        pair = budget(p0, p1)
        n, k = pair or (">2000", "-")
        # Six-place bounds rounded outwards. Decisions use the full integers.
        size = ceil(1_000_000 * tail(n, k, p0)) if pair else "-"
        power = 1_000_000 * tail(n, k, p1) // 1 if pair else "-"
        yield dict(p0=p0, p1=p1, n=n, k=k, ballots4=4*n if pair else "-",
                   size_ppm_upper=size, power_ppm_lower=power)


def sources():
    yield "complete", 0
    for name, masks in (("cell", CELLS), ("row", ROWS), ("cue", COLUMNS)):
        for mask in masks:
            yield name + " " + labels(mask), mask
    for name, ids in (("independent", ("main", "backup")), ("copies", ("main", "main"))):
        for lost in dict.fromkeys(ids):
            yield name + " lose " + lost, remaining_loss([(i, FULL_LOSS) for i in ids], lost)
    yield "unlocated error", None


def minimum(condition):
    working = [FULL_LOSS ^ mask for mask in range(FULL_LOSS + 1) if condition(mask)]
    if not working:
        return None, 0, "-"
    least = min(x.bit_count() for x in working)
    plans = sorted(x for x in working if x.bit_count() == least)
    return least, len(plans), labels(plans[0])


def evaluate():
    failures, clean, masks, patterns = {}, {}, [], {}
    summary, endpoints = Counter(), set()
    for mask in range(FULL_LOSS + 1):
        row = dict(missing=mask)
        clean[mask] = {}
        for name, (extremes, unrestricted) in comparisons(families(mask)):
            ref = optimize(extremes)
            clean[mask][name] = ref
            row[name] = patterns.setdefault((extremes, unrestricted), len(patterns))
            require(failures, "L977", (ref.gap > 0) == unrestricted and (mask or ref.gap),
                    f"mask {mask} {name}")
            for s, e, item, agrees in grid(extremes):
                require(failures, "L981", agrees, f"mask {mask} {name} {s} {e}")
                if item.gap:
                    endpoints.add((item.p0, item.p1))
                    summary[name, s, e] += 1
        masks.append(row)

    # A refinement fills one unknown with the registered value, never its opposite.
    edges = 0
    for mask, results in clean.items():
        for bit in CELLS:
            if mask & bit:
                for name, old in results.items():
                    edges += 1
                    require(failures, "L980", clean[mask ^ bit][name].gap >= old.gap,
                            f"mask {mask} bit {bit} {name}")

    def all_pairs(mask):
        return all(clean[mask][p].gap for p in PAIRS)

    def primary(mask):
        return clean[mask][PRIMARY].gap > 0

    pattern_extremes = [item[0] for item in patterns]

    def stressed(mask):
        return optimize(pattern_extremes[masks[mask][PRIMARY]], *STRESS).gap > 0

    # Exploratory after the registered sweep. Check necessity as well as sufficiency.
    protections = Counter()
    for mask in clean:
        known = set(labels(mask ^ FULL_LOSS).split())
        core = {"V0", "V1", "V2", "A0"} <= known
        d = bool(known & {"D0", "D1"})
        w = bool(known & {"W0", "W2"})
        predicted = (42 if {"D0", "W0"} <= known else 103) if core and d and w else "none"
        result = optimize(pattern_extremes[masks[mask][PRIMARY]], *STRESS)
        observed, _ = allocation(result)
        if predicted != observed:
            raise ArithmeticError(("supplementary rule", mask))
        protections[observed] += 1

    minimums = []
    for name, predicate in (("all pairs", all_pairs), ("primary", primary),
                            ("primary stress", stressed)):
        cost, count, example = minimum(predicate)
        minimums.append(dict(goal=name, working=sum(map(predicate, clean)), minimum=cost,
                             at_minimum=count, first_verified=example))
    a, b = (x["minimum"] for x in minimums[:2])
    require(failures, "L979", None not in (a, b) and a >= 6 and b < a,
            f"pairs {a} primary {b}")

    plans = []
    for (extremes, unrestricted), index in patterns.items():
        g = optimize(extremes).gap
        for s, e, result, _ in grid(extremes):
            n, k = allocation(result)
            plans.append(dict(pattern=index, unrestricted_clean=int(unrestricted),
                              clean_gap=g, s=s, e=e, boundary=s*g / (1 + s*g),
                              group=result.group, p1=result.p1, p0=result.p0,
                              gap=result.gap, n=n, k=k))

    losses, failed_rows = [], []
    for source, mask in sources():
        columns = families(mask) if mask is not None else hidden_error()
        tests = dict(comparisons(columns))
        primary_bounds = tests[PRIMARY][0]
        plain = optimize(primary_bounds)
        result = optimize(primary_bounds, *STRESS)
        n, k = allocation(result)
        separated = [name for name in PAIRS if optimize(tests[name][0]).gap]
        losses.append(dict(source=source, pairs=len(separated), primary_gap=plain.gap,
                           stress_gap=result.gap, n=n, k=k))
        if mask is None:
            hidden = {name: optimize(x[0]) for name, x in tests.items()}
            endpoints.update((r.p0, r.p1) for r in hidden.values() if r.gap)
            continue
        if mask in CELLS or mask in ROWS:
            require(failures, "L978", len(separated) == 6, source)
        if mask in COLUMNS:
            require(failures, "L978", len(separated) < 6, source)
        if source.startswith("independent"):
            require(failures, "L978", mask == 0 and all_pairs(mask) and primary(mask), source)
            require(failures, "L983", (n, k) == (losses[0]["n"], losses[0]["k"]), source)
        if source.startswith("copies"):
            require(failures, "L978", not separated and not plain.gap, source)
        if mask in CELLS:
            require(failures, "L983", result.gap > 0, source)
        if mask in ROWS and not result.gap:
            failed_rows.append(source)
    require(failures, "L983", failed_rows, "no failed row")
    silent = [name for name in TESTS if not hidden[name].gap and
              all(clean[m][name].gap for m in CELLS)]
    require(failures, "L980", silent, "no difference for unlocated errors")

    complete = []
    base = pattern_extremes[masks[0][PRIMARY]]
    for s, e, item, _ in grid(base):
        n, k = allocation(item)
        complete.append(dict(s=s, e=e, group=item.group, gap=item.gap,
                             p0=item.p0, p1=item.p1, n=n, k=k))
        if s == F(1, 2) and e in (0, F(1, 10)):
            require(failures, "L982", isinstance(n, int) and n <= 200, f"e {e} n {n}")
        if s == F(1, 4) and e == F(1, 10):
            require(failures, "L982", item.gap == 0, f"quarter signal gap {item.gap}")

    sensitivity = [dict(s=s, e=e, **{name: summary[name, s, e] for name in TESTS})
                   for s, e in GRID]
    checks = [dict(masks=len(masks), comparisons=len(masks)*len(TESTS), edges=edges,
                   stress_tests=len(masks)*len(TESTS)*len(GRID), silent=" ".join(silent))]
    verdicts = [dict(claim=c, status="refuted" if c in failures else "reproduced",
                     first_failure=failures.get(c, "-")) for c in CLAIMS]
    signs = [item[1] for item in patterns]
    scores = []
    for name in TESTS:
        count = sum(bool(clean[m][name].gap) for m in clean)
        real = sum(signs[row[name]] for row in masks)
        scores.append(dict(contrast=name, indicator=count, unrestricted=real,
                           score_only=real-count, overlap=len(masks)-real))
    supplement = [dict(n=n, masks=protections[n]) for n in (42, 103, "none")]
    return {"protection": supplement, "scores": scores, "masks": masks, "patterns": plans, "minimum": minimums, "losses": losses,
            "sensitivity": sensitivity, "complete": complete,
            "budgets": list(budget_rows(endpoints)), "checks": checks, "verdicts": verdicts}

"""Exhaustive checks for M6m. Probabilities use integer units of 1/lcm(1,...,n)."""

from collections import Counter
import csv
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import comb, lcm
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def laws(n):
    """One vector per marked set, indexed by mask. Index zero is the fallback."""
    unit = lcm(*range(1, n + 1))
    full = (1 << n) - 1
    vectors = []
    for mask in range(full + 1):
        support = mask or full
        weight = unit // support.bit_count()
        vectors.append(tuple(weight if support & (1 << i) else 0 for i in range(n)))
    return unit, vectors


@dataclass(frozen=True)
class Column:
    flags: str
    marked: int
    clear: int
    uniform: bool
    possible: frozenset
    low: tuple
    high: tuple


def column(flags, vectors):
    marked = sum(1 << i for i, bit in enumerate(flags) if bit == "1")
    clear = sum(1 << i for i, bit in enumerate(flags) if bit == "0")
    possible = frozenset(v for mask, v in enumerate(vectors)
                         if mask & marked == marked and not mask & clear)
    coordinates = list(zip(*possible))
    return Column(flags, marked, clear, not marked or not clear, possible,
                  tuple(map(min, coordinates)), tuple(map(max, coordinates)))


def compatible(a, b):
    # Same completion, or different completions both producing uniform choice.
    return not (a.marked & b.clear or b.marked & a.clear) or (a.uniform and b.uniform)


def contrast(a, b):
    best = 0
    for lo, hi, other_lo, other_hi in zip(a.low, a.high, b.low, b.high):
        if lo - other_hi > best:
            best = lo - other_hi
        if other_lo - hi > best:
            best = other_lo - hi
    return best


def require(failures, claim, passed, detail):
    if not passed:
        failures.setdefault(claim, str(detail))


def pairs(n, archive, failures):
    unit, vectors = laws(n)
    columns = [column("".join(bits), vectors) for bits in product("01?", repeat=n)]
    shared = directional = no_direction = wrong_law = wrong_direction = 0
    histogram = Counter()
    separated_gaps = Counter()
    minimum = None
    witness = ("-", "-")
    for a in columns:
        for b in columns:
            common = not a.possible.isdisjoint(b.possible)
            g = contrast(a, b)
            histogram[g] += 1
            shared += common
            directional += g > 0
            if common != compatible(a, b):
                wrong_law += 1
                require(failures, "L965", False, (a.flags, b.flags, "law criterion"))
            if common != (g == 0):
                wrong_direction += 1
                require(failures, "L965", False, (a.flags, b.flags, "direction"))
            if not common:
                separated_gaps[g] += 1
                if not g:
                    no_direction += 1
                    if n >= 2:
                        require(failures, "L966", False, (a.flags, b.flags, "zero"))
                elif minimum is None or g < minimum:
                    minimum = g
                    witness = (a.flags, b.flags)
    total = histogram.total()
    predicted = 7**n + 2 * (4**n - 3**n)
    counts = dict(n=n, pairs=total, shared=shared, separated=total - shared,
                  directional=directional, no_direction=no_direction)
    require(failures, "L965", total == 9**n and shared == predicted, counts)
    if 2 <= n <= 4:
        require(failures, "L965", counts == archive.get(n), ("M6l", counts))
    if n == 1:
        require(failures, "L965", shared == 9 and not directional and minimum is None, counts)
    counts.update(predicted=predicted, law_errors=wrong_law, direction_errors=wrong_direction)
    bins = [dict(n=n, gap=Fraction(g, unit), pairs=count)
            for g, count in sorted(histogram.items())]
    if n == 1:
        return counts, bins, None
    a = column("10" + "?" * (n - 2), vectors)
    b = column("0" + "?" * (n - 1), vectors)
    fixed = Fraction(contrast(a, b), unit)
    floor = Fraction(1, n * (n - 1))
    observed = Fraction(minimum, unit) if minimum is not None else "-"
    margin = dict(n=n, minimum=observed, frequency=separated_gaps[minimum], predicted=floor, construction=fixed,
                  first_A=witness[0], first_B=witness[1])
    require(failures, "L966", observed == fixed == floor and
            a.possible.isdisjoint(b.possible), margin)
    return counts, bins, margin


def quotas(n, failures):
    _, vectors = laws(n)
    uniform = vectors[0]
    for k in range(n + 1):
        choices = [v for mask, v in enumerate(vectors) if mask.bit_count() == k]
        both = sum(min(values) < u < max(values)
                   for values, u in zip(zip(*choices), uniform))
        shared = int(uniform in choices)
        row = dict(n=n, k=k, subsets=len(choices), shared=shared, both_signs=both)
        interior = 0 < k < n
        require(failures, "L967", len(choices) == comb(n, k) and shared == int(not interior)
                and both == (n if interior else 0), row)
        yield row


def evaluate():
    with (ROOT.parent / "m6l" / "pairs.csv").open(encoding="utf-8", newline="") as src:
        prior = [{k: int(v) for k, v in r.items()} for r in csv.DictReader(src)]
    if [r["n"] for r in prior] != [2, 3, 4]:
        raise ValueError("incomplete M6l reference")
    archive = {r["n"]: r for r in prior}
    failures = {}
    outputs = {name: [] for name in ("pairs.csv", "margins.csv", "gaps.csv", "quotas.csv")}
    for n in range(1, 8):
        counts, bins, margin = pairs(n, archive, failures)
        outputs["pairs.csv"].append(counts)
        outputs["gaps.csv"].extend(bins)
        if margin is not None:
            outputs["margins.csv"].append(margin)
            outputs["quotas.csv"].extend(quotas(n, failures))
    outputs["verdicts.csv"] = [
        dict(claim=k, status="refuted" if k in failures else "reproduced",
             first_failure=failures.get(k, "-")) for k in ("L965", "L966", "L967")
    ]
    return outputs

"""Independent checks on saved CSVs. Only standard library arithmetic."""

import csv
from fractions import Fraction as F
from functools import cache
from itertools import permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def possible(cue, missing):
    """Return probabilities in sixths, from binary fillings of this column."""
    rows = set()
    for bits in product((0, 1), repeat=3):
        if all(b == int(i == cue) or missing & (1 << (3*cue+i))
               for i, b in enumerate(bits)):
            rows.add(tuple(6*b // sum(bits) for b in bits) if any(bits) else (2, 2, 2))
    return tuple(sorted(rows))


@cache
def compare(a, b):
    diffs = {tuple(p[i]-q[i] for i in range(3)) for p in a for q in b}
    # Every nonconstant score can be shifted and scaled to a permutation of
    # (0, t, 1). Intersect the strict inequalities for t in [0,1].
    real = False
    for _, j, k in permutations(range(3)):
        lo, hi = F(0), F(1)
        for d in diffs:
            if d[j] > 0:
                lo = max(lo, F(-d[k], d[j]))
            elif d[j] < 0:
                hi = min(hi, F(-d[k], d[j]))
            elif d[k] <= 0:
                break
        else:
            if lo < hi:
                real = True
    # Every nonconstant indicator on three names is a singleton or its complement.
    gap = max([0] + [min(sign*d[i] for d in diffs)
                     for sign in (-1, 1) for i in range(3)])
    return real, F(gap, 6)


def check_masks():
    names = ("V:DWA", "V:D", "V:W", "V:A", "D:W", "D:A", "W:A")
    records = read("masks")
    patterns = {row["pattern"]: row for row in read("patterns")
                if row["s"] == "1" and row["e"] == "0"}
    if [int(x["missing"]) for x in records] != list(range(4096)):
        raise ValueError("incomplete masks")
    score_only = dict.fromkeys(names, 0)
    for mask, row in enumerate(records):
        cols = {v: possible(i, mask) for i, v in enumerate("VDWA")}
        for test in names:
            rivals = tuple(sorted({q for name in test[2:] for q in cols[name]}))
            real, gap = compare(cols[test[0]], rivals)
            saved = patterns[row[test]]
            if real != int(saved["unrestricted_clean"]) or gap != F(saved["gap"]):
                raise ArithmeticError((mask, test))
            if real and gap == 0:
                score_only[test] += 1
    return score_only


def pascal(p0, p1, cap):
    """Build the entire mass function for each n. No moving threshold recurrence."""
    left = right = [1]
    a, b = p0.numerator, p0.denominator - p0.numerator
    c, d = p1.numerator, p1.denominator - p1.numerator
    for n in range(1, cap + 1):
        left = [b*x+a*y for x, y in zip(left+[0], [0]+left)]
        right = [d*x+c*y for x, y in zip(right+[0], [0]+right)]
        u, v = sum(left), sum(right)
        null, alt = u, v
        for k, (x, y) in enumerate(zip(left, right, strict=True), 1):
            null -= x
            alt -= y
            if 20*null <= u:
                if 5*alt >= 4*v:
                    return n, k
                break
    return None


def check_budgets():
    rows = read("budgets")
    expected = {(r["p0"], r["p1"]) for r in read("patterns") if F(r["gap"]) > 0}
    if {(r["p0"], r["p1"]) for r in rows} != expected or len(rows) != len(expected):
        raise ValueError("endpoint coverage")
    for r in rows:
        pair = pascal(F(r["p0"]), F(r["p1"]), 2000)
        if tuple(map(str, pair or (">2000", "-"))) != (r["n"], r["k"]):
            raise ArithmeticError(r)
    return len(rows)


if __name__ == "__main__":
    print("Unrestricted score only", check_masks())
    print("Threshold and cap decisions verified", check_budgets())

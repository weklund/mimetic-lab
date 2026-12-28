"""M6h. Exact arithmetic on artificial events only. No sampling or fitting."""

import csv
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAIRS = ((F(1, 2), F(1, 2)), (F(1, 3), F(2, 3)), (F(1), F(0)), (F(2), F(1)))
WEIGHTS = sorted({w for pair in PAIRS for w in pair})
MULTIPLIERS = (0, 1, 2, 10, 100)


@dataclass(frozen=True)
class Event:
    y: int
    r: int
    k: int
    a: int
    cap: int

    def __post_init__(self):
        if not (self.y in (0, 1) and self.y <= self.k <= self.r - 1 + self.y
                and 0 <= self.a <= self.cap):
            raise ValueError(f"invalid observed counts or range {self}")

    def score(self, d, x):
        # Also used without an upper cap in L918.
        if not (self.a <= d and 0 <= x <= d):
            raise ValueError("invalid completion")
        return self.y - F(self.k + x, self.r + d)

    def values(self):
        # Explicit assignments, independent of the proposed extrema.
        return {self.score(d, sum(bits))
                for d in range(self.a, self.cap + 1)
                for bits in product((0, 1), repeat=d)}

    def bounds(self):
        n = self.r + self.cap
        return self.y - F(self.k + self.cap, n), self.y - F(self.k, n)

    def reveal(self, b):
        if b not in (0, 1) or self.a != self.cap or self.a == 0:
            raise ValueError("need one hidden bit at a fixed size")
        return Event(self.y, self.r + 1, self.k + b, self.a - 1, self.cap - 1)


GRID = tuple(Event(y, r, k, a, cap)
             for r in range(1, 4) for y in (0, 1) for k in range(y, r + y)
             for cap in range(4) for a in range(cap + 1))
ORIGINAL = Event(1, 1, 1, 1, 1), Event(0, 1, 0, 1, 1)
UNEQUAL = Event(1, 2, 1, 1, 1), Event(0, 3, 1, 2, 2)


def pairs():
    # Scale once so the inner Cartesian product uses exact integer addition.
    # Roster sizes are 1..6 and the weight denominators divide 6.
    def units(q):
        z = q * 360
        if z.denominator != 1:
            raise ValueError("inexact units")
        return z.numerator

    def weighted(e, w):
        lo, hi = e.bounds()
        return (tuple(units(w * z) for z in e.values()), units(w * lo), units(w * hi),
                units(w * F(e.cap, e.r + e.cap)), w == 0 or e.cap == 0)

    out = []
    for p, q in PAIRS:
        count = point = positive = negative = both = gaps = errors = 0
        left = [weighted(e, p) for e in GRID]
        right = [weighted(e, q) for e in GRID]
        for (xs, l, u, dx, fixed_x), (ys, m, v, dy, fixed_y) in product(left, right):
            vals = {x + y for x in xs for y in ys}
            lo, hi = l + m, u + v
            pos = all(z > 0 for z in vals)
            neg = all(z < 0 for z in vals)
            crosses = any(z < 0 for z in vals) and any(z > 0 for z in vals)
            count += 1
            point += len(vals) == 1
            positive += pos
            negative += neg
            both += crosses
            gaps += crosses and 0 not in vals
            errors += not (min(vals) == lo and max(vals) == hi and hi - lo == dx + dy
                           and (len(vals) == 1) == (fixed_x and fixed_y)
                           and pos == (lo > 0) and neg == (hi < 0) and crosses == (lo < 0 < hi))
        out.append(dict(w1=p, w2=q, pairs=count, point=point, positive=positive,
                        negative=negative, both=both, both_without_zero=gaps, errors=errors))
    return out


def reveals():
    out = []
    for w, bit in product(WEIGHTS, (0, 1)):
        count = errors = 0
        for e in GRID:
            if e.a == 0 or e.a != e.cap:
                continue
            before, after = e.values(), e.reveal(bit).values()
            step = w / (e.r + e.a)
            count += 1
            errors += not (after <= before
                           and w * (min(after) - min(before)) == (1 - bit) * step
                           and w * (max(before) - max(after)) == bit * step
                           and w * (max(before) - min(before) - max(after) + min(after)) == step)
        out.append(dict(weight=w, bit=bit, cases=count, errors=errors))
    return out


def fixture(a, b):
    return {(x, y): (a.score(a.cap, x) + b.score(b.cap, y)) / 2
            for x in range(a.cap + 1) for y in range(b.cap + 1)}


def complete():
    a, b = Event(1, 2, 1, 0, 0), Event(0, 5, 2, 0, 0)
    total = a.r + b.r
    z1, z2 = a.score(0, 0), b.score(0, 0)
    return dict(equal=(z1 + z2) / 2, size=(a.r * z1 + b.r * z2) / total,
                mixed=F(a.y + b.y, 2) - F(a.k + b.k, total))


def distances(e, t, w):
    d = e.a + t * e.r
    return (w * (e.score(d, d) - (e.y - 1)), w * (e.y - e.score(d, 0)))


def margins():
    # Keep repeated (y,r,k,a) entries when dropping the cap, as registered.
    mixed = Event(1, 2, 1, 0, 0)
    out = []
    for t in MULTIPLIERS:
        left, right = distances(mixed, t, F(1))
        limit = F(1, 1 + t)
        errors = int(not (0 < left <= limit and 0 < right <= limit))
        worst = F(0)
        for e, w in product(GRID, WEIGHTS):
            lo, hi = distances(e, t, w)
            errors += not (0 <= lo <= w * limit and 0 <= hi <= w * limit)
            worst = max(worst, lo, hi)
        out.append(dict(t=t, cases=len(GRID) * len(WEIGHTS), max_gap=worst,
                        mixed_lower_gap=left, mixed_upper_gap=right,
                        mixed_tolerance=limit, errors=errors))
    return out


def evaluate():
    grid, moves, limits = pairs(), reveals(), margins()
    base, other = fixture(*ORIGINAL), fixture(*UNEQUAL)
    with (ROOT.parent / "m6g" / "completions.csv").open(encoding="utf-8", newline="") as f:
        prior = list(csv.DictReader(f))
    old = {(int(r["unselected_first"]), int(r["unselected_second"])): F(r["excess"])
           for r in prior}
    constrained = [z for (x, y), z in base.items() if x + y == 1]
    weights = complete()
    checks = {
        "L914": (len(GRID) == len(set(GRID)) == 120 and len(grid) == 4
                 and sum(r["pairs"] for r in grid) == 57600
                 and sum(r["cases"] for r in moves) == 432
                 and all(r["errors"] == 0 for r in grid + moves)),
        "L915": (len(prior) == 4 and base == old and len(other) == 6
                 and min(other.values()) == F(-2, 15) and max(other.values()) == F(7, 30)
                 and 0 not in other.values()),
        "L916": weights == dict(equal=F(1, 20), size=F(-1, 7), mixed=F(1, 14)),
        "L917": constrained == [0, 0] and min(base.values()) < 0 < max(base.values()),
        "L918": len(limits) == 5 and all(r["cases"] == 720 and not r["errors"] for r in limits),
    }
    return {
        "pairs.csv": grid, "reveals.csv": moves, "limits.csv": limits,
        "completions.csv": [dict(example=name, x1=x, x2=y, excess=z,
                                 quota_allowed=int(x + y == 1) if name == "L906" else "")
                            for name, table in (("L906", base), ("unequal", other))
                            for (x, y), z in table.items()],
        "weights.csv": [weights],
        "verdicts.csv": [dict(claim=k, status="reproduced" if ok else "refuted")
                         for k, ok in checks.items()],
    }

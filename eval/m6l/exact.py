"""Exact tests on artificial flags only. No selected person or behavioral endpoint."""

from collections import Counter
from functools import cache
from fractions import Fraction
from itertools import combinations, product
from math import perm

from eval.m6g.exact import choice

SIZES = (2, 3, 4)
PAIRS = tuple(combinations(range(4), 2))


@cache
def columns(n):
    return tuple(product((0, 1), repeat=n))


@cache
def erase(column, positions):
    return tuple(None if i in positions else b for i, b in enumerate(column))


@cache
def laws(partial):
    # Enumerate full distributions, including the all-clear fallback.
    return frozenset(choice(c) for c in columns(len(partial))
                     if all(x is None or x == y for x, y in zip(partial, c, strict=True)))


@cache
def separated(a, b):
    return laws(a).isdisjoint(laws(b))


def compatible(a, b):
    """Independent criterion on the known bits, with both encodings of uniform."""
    conflict = any(x != y and None not in (x, y) for x, y in zip(a, b, strict=True))
    both_uniform = all(0 not in col or 1 not in col for col in (a, b))
    return not conflict or both_uniform


@cache
def ranges(col):
    return tuple((min(p), max(p)) for p in zip(*laws(col), strict=True))


def directional(a, b):
    return any(xmin > ymax or ymin > xmax
               for (xmin, xmax), (ymin, ymax) in zip(ranges(a), ranges(b), strict=True))


def pair_tests(n, checks):
    partials = tuple(product((0, 1, None), repeat=n))
    shared = strict = neither = 0
    for a, b in product(partials, repeat=2):
        different = separated(a, b)
        contrast = directional(a, b)
        checks.require(955, compatible(a, b) == (not different), (a, b))
        checks.require(959, not contrast or different, (a, b))
        if different and not contrast:
            checks.example("separated_without_direction", (a, b))
            neither += 1
        shared += not different
        strict += contrast
    if shared + strict + neither != 9 ** n:
        raise ValueError("pair coverage")
    return dict(n=n, pairs=9 ** n, shared=shared, separated=9 ** n - shared,
                directional=strict, no_direction=neither)


@cache
def loss_tests(a, b):
    """Loss can affect either cue, both, or neither. Test every position."""
    one_cell = one_row = True
    for i in range(len(a)):
        left, right = erase(a, (i,)), erase(b, (i,))
        one_cell &= separated(left, b) and separated(a, right)
        one_row &= separated(left, right)
    return one_cell, one_row


def distinct(frame):
    return all(separated(frame[i], frame[j]) for i, j in PAIRS)


def sole_favorites(frame):
    return len(set(frame)) == 4 and all(sum(col) == 1 for col in frame)


@cache
def lost_rows(origins):
    """Each row lists all origins able to supply its four cue values."""
    sources = sorted({s for row in origins for s in row})
    return tuple(tuple(i for i, row in enumerate(origins) if all(s == lost for s in row))
                 for lost in sources)


def survives(frame, origins):
    return all(distinct(tuple(erase(c, hidden) for c in frame)) for hidden in lost_rows(origins))


def protected(frame, backed):
    """Origin 0 is the register. Each backup has its own origin."""
    return survives(frame, tuple((0, i+1) if i in backed else (0,) for i in range(len(frame[0]))))


def favorite_tests(frame, plans, checks):
    for i in range(4):
        reduced = tuple(erase(c, (i,)) for c in frame)
        loses = any(any(p[c.index(1)] != 1 for p in laws(x))
                    for c, x in zip(frame, reduced, strict=True))
        checks.require(958, distinct(reduced) and loses, (frame, i))
    for k, plan in enumerate(plans):
        for backup in combinations(range(4), k):
            plan["plans"] += 1
            survives = protected(frame, backup)
            plan["survive"] += survives
            if k in (2, 3):
                checks.require(961, survives == (k == 3), (frame, backup))


def frame_tests(n, checks, plans):
    full = cell = row = cue = independent = copied = favorites = 0
    all_unknown = (None,) * n
    # A cue erased from an otherwise complete roster can meet any one rival.
    # Verify every rival column, irrespective of the other two columns.
    for c in columns(n):
        checks.require(956, not separated(all_unknown, c), c)
        support = tuple(i for i, x in enumerate(c) if x) or tuple(range(n))
        direct = tuple(Fraction(i in support, len(support)) for i in range(n))
        if laws(c) != {direct}:
            raise ValueError("M6g distribution mismatch")
    for frame in product(columns(n), repeat=4):
        baseline = distinct(frame)
        single = all(loss_tests(frame[i], frame[j])[0] for i, j in PAIRS)
        person = all(loss_tests(frame[i], frame[j])[1] for i, j in PAIRS)
        checks.require(957, (not person or single) and (not single or baseline), frame)
        if baseline and not single:
            checks.example("complete_only", frame)
        if single and not person:
            checks.example("cell_but_not_row", frame)
        lost_cue = all(distinct(frame[:i] + (all_unknown,) + frame[i + 1:]) for i in range(4))
        checks.require(956, not lost_cue, frame)
        # One independent register remains intact. Both derivatives of a lost
        # sole origin lose all their cells at once.
        retained = survives(frame, ((0, 1),) * n)
        duplicate = survives(frame, ((0, 0),) * n)
        checks.require(960, retained == baseline and not duplicate, frame)
        full += baseline
        cell += single
        row += person
        cue += lost_cue
        independent += retained
        copied += duplicate
        if sole_favorites(frame):
            favorites += 1
            favorite_tests(frame, plans, checks)
    k = 2 ** n - 2
    formula = perm(k, 4) + 8 * perm(k, 3)
    checks.require(954, full == formula and favorites == perm(n, 4), (n, full, favorites))
    return dict(n=n, frames=16 ** n, complete=full, formula=formula, cell=cell, row=row,
                cue=cue, independent=independent, copied=copied, favorites=favorites)


class Checks:
    required = {"complete_only": 957, "cell_but_not_row": 957,
                "separated_without_direction": 959}

    def __init__(self):
        self.checks = Counter()
        self.failures = {}
        self.examples = {}

    def require(self, claim, passed, case):
        self.checks[claim] += 1
        if not passed:
            self.failures.setdefault(f"L{claim}", case)

    def example(self, name, case):
        self.examples.setdefault(name, case)

    def finish(self):
        missing = sorted(self.required.keys() - self.examples.keys())
        for name in missing:
            self.require(self.required[name], False, {"missing": name})
        decisions = []
        for claim in range(954, 962):
            if not self.checks[claim]:
                raise ValueError("incomplete grid")
            key = f"L{claim}"
            status = "refuted" if key in self.failures else "reproduced"
            decisions.append(dict(claim=key, status=status))
        return decisions, dict(examples=self.examples, failures=self.failures, missing=missing)


def evaluate():
    checks = Checks()
    plans = [dict(backups=i, plans=0, survive=0) for i in range(5)]
    pairs = [pair_tests(n, checks) for n in SIZES]
    frames = [frame_tests(n, checks, plans) for n in SIZES]
    if [row["plans"] for row in plans] != [24, 96, 144, 96, 24]:
        raise ValueError("backup coverage")
    decisions, witnesses = checks.finish()
    return {"pairs.csv": pairs, "frames.csv": frames, "backups.csv": plans,
            "verdicts.csv": decisions}, witnesses

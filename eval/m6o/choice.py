"""Reference masks, group scores and contamination bounds. All probabilities exact."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from typing import NamedTuple

from eval.m6n.certificates import certify, law

CUES = "VDWA"
REFERENCE = (1, 2, 4, 0)
PRIMARY = "V:DWA"
PAIRS = tuple(":".join(pair) for pair in combinations(CUES, 2))
TESTS = (PRIMARY, *PAIRS)
CELLS = tuple(1 << i for i in range(12))
ROWS = tuple(sum(1 << (3 * j + i) for j in range(4)) for i in range(3))
COLUMNS = tuple(7 << (3 * j) for j in range(4))
FULL_LOSS = (1 << 12) - 1
SIGNALS = (F(1, 4), F(1, 2), F(1))
ERRORS = (F(0), F(1, 20), F(1, 10), F(1, 5))
STRESS = F(1, 2), F(1, 10)
GRID = tuple(product(SIGNALS, ERRORS))
GROUPS = tuple(tuple((g >> i) & 1 for i in range(3)) for g in range(8))


def labels(mask):
    return " ".join(cue + str(i) for j, cue in enumerate(CUES) for i in range(3)
                    if mask & (1 << (3 * j + i))) or "-"


def remaining_loss(origins, lost):
    """Coverage is by original source. Files from a common origin fail together."""
    available = 0
    for origin, coverage in origins:
        if origin != lost:
            available |= coverage
    return FULL_LOSS ^ available


@cache
def column(base, missing):
    return tuple(sorted({law(3, x) for x in range(8) if (x ^ base) & ~missing == 0}))


def families(mask):
    if not 0 <= mask <= FULL_LOSS:
        raise ValueError("mask must have twelve bits")
    return {cue: column(base, mask >> (3 * i) & 7)
            for i, (cue, base) in enumerate(zip(CUES, REFERENCE, strict=True))}


def hidden_error():
    # Project the unchanged record and each possible single flip onto each rule.
    # The rules may use different mixtures, so these projections suffice.
    records = [REFERENCE]
    for j, i in product(range(4), range(3)):
        record = list(REFERENCE)
        record[j] ^= 1 << i
        records.append(record)
    return {cue: tuple(sorted({law(3, row[j]) for row in records}))
            for j, cue in enumerate(CUES)}


class Result(NamedTuple):
    group: int
    p1: F
    p0: F

    @property
    def gap(self):
        return self.p1 - self.p0


@cache
def bounds(left, right):
    """Extreme expectations are attained on pure laws, even for pooled rivals."""
    def values(laws, group):
        return (sum(p for p, bit in zip(row, group, strict=True) if bit) for row in laws)
    return tuple((min(values(left, group)), max(values(right, group))) for group in GROUPS)


@cache
def shifted(g, value, signal, error, lower):
    group = GROUPS[g]
    mixed = signal * value + (1 - signal) * F(sum(group), 3)
    # Allow any replacement name, including the original one.
    optimize = min if lower else max
    return optimize((1 - error) * mixed + error * bit for bit in group)


@cache
def optimize(extremes, signal=F(1), error=F(0)):
    candidates = (Result(g, shifted(g, low, signal, error, True),
                         shifted(g, high, signal, error, False))
                  for g, (low, high) in enumerate(extremes))
    return max(candidates, key=lambda item: item.gap)


@cache
def screen(left, right):
    """Compute all eight indicator bounds and separately certify the unrestricted test."""
    cert = certify(left, right)
    if not cert.valid(left, right):
        raise ArithmeticError("invalid unrestricted certificate")
    return bounds(left, right), bool(cert.score)


def comparisons(columns):
    for name in TESTS:
        a, rivals = name.split(":")
        right = tuple(sorted(set().union(*(columns[b] for b in rivals))))
        yield name, screen(columns[a], right)

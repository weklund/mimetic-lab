"""Exhaustive screening of preselected binary checks on artificial records."""

from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations

from .certificates import Certificate, certify, probability


@dataclass(frozen=True)
class Record:
    a: tuple
    b: tuple
    bits: tuple


@dataclass(frozen=True)
class Cell:
    answer: tuple
    indices: tuple
    certificate: Certificate


def validate(records):
    if not records:
        raise ValueError("empty record universe")
    n, checks = len(records[0].a), len(records[0].bits)
    for row in records:
        if len(row.bits) != checks or any(type(x) is not int or x not in (0, 1)
                                          for x in row.bits):
            raise ValueError("expected a fixed number of binary answers")
        if any(len(p) != n or not probability(p) for p in (row.a, row.b)):
            raise ValueError("inconsistent or inexact probability vectors")
    return checks


@lru_cache(maxsize=2048)
def checked(a, b):
    result = certify(a, b)
    if not result.valid(a, b):
        raise ArithmeticError("invalid certificate")
    return result


def plans(records):
    """Yield every fixed plan with a certificate per attainable answer.

    For a failed cell the two mixing vectors use the record order in indices.
    For a passing cell the score uses roster order, oriented toward rule A.
    """
    count = validate(records)
    for size in range(count + 1):
        for plan in combinations(range(count), size):
            groups = {}
            for index, row in enumerate(records):
                key = tuple(row.bits[i] for i in plan)
                groups.setdefault(key, []).append(index)
            cells = []
            for answer, indices in sorted(groups.items()):
                a = tuple(records[i].a for i in indices)
                b = tuple(records[i].b for i in indices)
                cells.append(Cell(answer, tuple(indices), checked(a, b)))
            yield plan, cells


def minimum(records):
    """Return the first minimum plan and its cells, or None if impossible."""
    for plan, cells in plans(records):
        if all(cell.certificate.score for cell in cells):
            return plan, cells
    return None

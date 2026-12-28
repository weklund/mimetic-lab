"""I4 voter laws passed through an independent reporting channel."""

from fractions import Fraction as Q
from functools import cache
from itertools import product

from eval.i4.laws import PAIRS, distance, law, signal

ERRORS = tuple(Q(i, 100) for i in (0, 5, 10, 15, 20, 30, 50))
COUNTS = (0, 128, 256, 384, 512)
OVERLAP = Q(4, 27)


def require(condition, context):
    if not condition:
        raise ValueError(f"I5 verification failed at {context}")


@cache
def measured(rule, arm, error, repeats=1):
    """Z (or Z and Z') comes from the same X, even with duplicate reports."""
    require(repeats in (1, 2) and 0 <= error <= Q(1, 2), "channel")
    cells = {}
    for (x, d, y), p in law(rule, arm, "cue").items():
        for signs in product((0, 1), repeat=repeats):
            mass = p
            for z in signs:
                mass *= signal(z, x, 1-error)
            key = (*signs, d, y)
            cells[key] = cells.get(key, 0) + mass
    require(sum(cells.values()) == 1 and min(cells.values()) >= 0, "mass")
    require(all(p == cells[tuple(1-b for b in k)] for k, p in cells.items()), "symmetry")
    return cells


@cache
def table(rule, arm, error):
    """Four cells in row-major order, rows Z=D and columns Y=D (false first)."""
    cells = [Q(0)]*4
    for (z, d, y), mass in measured(rule, arm, error).items():
        cells[2*(z == d)+(y == d)] += mass
    return tuple(cells)


def contrast(rule, arm, error):
    a, b, c, d = table(rule, arm, error)
    return d/(c+d) - b/(a+b)


def disagreement(rule, arm, error):
    return sum(p for (z, w, _, _), p in measured(rule, arm, error, 2).items() if z != w)


def distance_at(pair, error):
    a, b, arm = pair
    return distance(measured(a, arm, error), measured(b, arm, error))


def algebra():
    """Four checks in claim order. Affine laws need two points, quadratics three."""
    attenuation = all(
        law(a, arm) == law(b, arm)
        and distance_at((a, b, arm), 0) > 0
        and all(distance_at((a, b, arm), e) == (1-2*e)*distance_at((a, b, arm), 0)
                for e in ERRORS)
        for a, b, arm in PAIRS
    )
    anchor = all(sum(table(r, "B", e)[2:]) == Q(7, 12)-e/6
                 for r in ("L", "GL") for e in ERRORS) and distance_at(PAIRS[0], 0) > 0
    # The largest copier contrast is 19/105. The primary contrast first
    # reaches it at (1-19/27)/2. Compare full cells as well as contrasts.
    overlap = (
        measured("S", "C", OVERLAP) == measured("GS", "C", 0)
        and (1-Q(19, 27))/2 == OVERLAP
        and all(sum(table(r, "C", e)[2:]) == Q(1, 2)
                and contrast(r, "C", e) == clean*(1-2*e)
                for r, clean in (("S", Q(27, 105)), ("GS", Q(19, 105)))
                for e in (*ERRORS, OVERLAP))
    )
    repeat = (
        all(disagreement(r, arm, e) == 2*e*(1-e)
            for a, b, arm in PAIRS for r in (a, b) for e in (*ERRORS, OVERLAP))
        and measured("S", "C", OVERLAP, 2) != measured("GS", "C", 0, 2)
    )
    return attenuation, anchor, overlap, repeat

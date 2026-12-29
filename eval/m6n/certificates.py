"""Exact certificates for a pre-choice comparison. Small finite inputs only."""

from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product


def law(n, mask):
    """Bit i marks person i. Zero selects uniformly over the full roster."""
    if n < 1 or not 0 <= mask < 2**n:
        raise ValueError("invalid roster or support")
    mask = mask or 2**n - 1
    return tuple(F((mask >> i) & 1, mask.bit_count()) for i in range(n))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def difference(a, b):
    return tuple(x - y for x, y in zip(a, b, strict=True))


def probability(p):
    return (all(isinstance(x, (int, F)) and x >= 0 for x in p) and sum(p) == 1)


def combine(rows, weights):
    return tuple(dot(weights, col) for col in zip(*rows, strict=True))


@dataclass(frozen=True)
class Certificate:
    score: tuple = ()
    left: tuple = ()
    right: tuple = ()

    def valid(self, a, b):
        """Check a submitted certificate without trusting the solver."""
        if self.score:
            return (not self.left and not self.right and len(self.score) == len(a[0])
                    and all(isinstance(x, (int, F)) for x in self.score)
                    and min(dot(self.score, p) for p in a) > max(dot(self.score, q) for q in b))
        return (len(a) == len(self.left) and len(b) == len(self.right)
                and probability(self.left) and probability(self.right)
                and combine(a, self.left) == combine(b, self.right))


def solve(matrix):
    """Unique solution of a square system given its augmented rows."""
    rows = [list(map(F, row)) for row in matrix]
    for i in range(len(rows)):
        pivot = next((j for j in range(i, len(rows)) if rows[j][i]), None)
        if pivot is None:
            return None
        rows[i], rows[pivot] = rows[pivot], rows[i]
        rows[i] = [x / rows[i][i] for x in rows[i]]
        for j, row in enumerate(rows):
            if j != i and row[i]:
                rows[j] = [x - row[i] * y for x, y in zip(row, rows[i], strict=True)]
    return tuple(row[-1] for row in rows)


def projection(points):
    """Barycentric coordinates of the affine point nearest zero, if unique."""
    first, *rest = points
    directions = [difference(p, first) for p in rest]
    coeff = solve([[dot(v, u) for u in directions] + [-dot(v, first)]
                   for v in directions])
    if coeff is None:
        return None
    return (1 - sum(coeff), *coeff)


def certify(a, b):
    """Return a strictly higher score for a or explicit equal mixtures."""
    if not a or not b:
        raise ValueError("each rule needs at least one law")
    n = len(a[0])
    if any(len(p) != n or not probability(p) for p in (*a, *b)):
        raise ValueError("a common roster and exact probability vectors are required")
    for i, p in enumerate(a):
        if p in b:
            j = b.index(p)
            return Certificate(left=tuple(int(t == i) for t in range(len(a))),
                               right=tuple(int(t == j) for t in range(len(b))))
    # The difference of two hulls is the hull of all pairwise differences.
    # A nearest point has an affinely independent representation with at
    # most n terms because all differences have coordinate sum zero.
    indices = tuple(product(range(len(a)), range(len(b))))
    diffs = tuple(difference(a[i], b[j]) for i, j in indices)
    for size in range(1, min(len(diffs), n) + 1):
        for which in combinations(range(len(diffs)), size):
            points = [diffs[t] for t in which]
            coeff = projection(points)
            if coeff is None or min(coeff) < 0:
                continue
            v = combine(points, coeff)
            if not any(v):
                left, right = [0] * len(a), [0] * len(b)
                for t, weight in zip(which, coeff, strict=True):
                    i, j = indices[t]
                    left[i] += weight
                    right[j] += weight
                return Certificate(left=tuple(left), right=tuple(right))
            if all(dot(v, d) > 0 for d in diffs):
                return Certificate(score=v)
    raise ArithmeticError("no certificate found, classification incomplete")


def segment_meets(a, b):
    """Independent test by intersecting lines in the two mixing parameters."""
    if not 1 <= len(a) <= 2 or not 1 <= len(b) <= 2:
        raise ValueError("expected points or segments")
    # x*t + y*u = z in each coordinate. A feasible subset of the closed
    # unit square has a vertex, even when one or both segments collapse.
    equations = [(q - p, r - s, r - p)
                 for p, q, r, s in zip(a[0], a[-1], b[0], b[-1], strict=True)]
    boundary = [(1, 0, 0), (1, 0, 1), (0, 1, 0), (0, 1, 1)]
    for (x, y, z), (u, v, w) in combinations(equations + boundary, 2):
        det = x * v - y * u
        if not det:
            continue
        t = F(z * v - y * w, det)
        h = F(x * w - z * u, det)
        if 0 <= t <= 1 and 0 <= h <= 1 and all(i * t + j * h == k for i, j, k in equations):
            return True
    return False

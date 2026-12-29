"""Construct an analyst's version space from a reported matching and observations."""

from dataclasses import dataclass
from itertools import product

from eval.m6j.model import WEIGHTS, additions, disagreements, matchings, score, vectors

SETTINGS = tuple(product(product((0, 1), repeat=2), WEIGHTS))
MENUS = ("I", "D", "B")
TARGETS = ("class", "score", "sign", "joint")


@dataclass(frozen=True)
class World:
    kind: str
    truth: tuple
    x: tuple


def universe(shape, report):
    """Enumerate from the report. M6j's generator works in the other direction."""
    for truth in matchings(shape):
        removed = set(report) - set(truth)
        added = set(truth) - set(report)
        for x in vectors(shape):
            switches = len(disagreements(x, truth))
            if truth == report and switches <= 1:
                yield World("C" if switches else "N", truth, x)
            elif not switches and (len(removed), len(added)) == (1, 0):
                yield World("F", truth, x)
            elif not switches and (len(removed), len(added)) == (0, 1):
                yield World("M", truth, x)


def observations(shape, worlds):
    """Include impossible evidence here so the projection check covers it too."""
    for seen in product((None, 0, 1), repeat=sum(shape)):
        visible = tuple(i for i, z in enumerate(seen) if z is not None)
        matching = tuple(i for i, w in enumerate(worlds)
                         if all(w.x[j] == seen[j] for j in visible))
        yield seen, None, matching
        for total in range(sum(shape) + 1):
            yield seen, total, tuple(i for i in matching if sum(worlds[i].x) == total)


def targets(shape, worlds, selected, weights):
    kinds = tuple(w.kind for w in worlds)
    scores = tuple(score(shape, selected, weights, w.x) for w in worlds)
    signs = tuple((s > 0) - (s < 0) for s in scores)
    return dict(zip(TARGETS, (kinds, scores, signs, tuple(zip(kinds, scores))), strict=True))


def bits(mask):
    """Individual questions as powers of two, ordered by position."""
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


class Questions:
    """First encode all cross-event identities, then flags in appearance order."""

    def __init__(self, shape, worlds):
        self.edges = additions(shape, ())
        m = len(self.edges)
        self.identity = (1 << m) - 1
        self.flags = tuple(1 << (i + m) for i in range(sum(shape)))
        self.answers = tuple(
            sum(1 << i for i, e in enumerate(self.edges) if e in w.truth)
            + sum(b for b, z in zip(self.flags, w.x, strict=True) if z)
            for w in worlds)
        if len(set(self.answers)) != len(worlds):
            raise ValueError("ambiguous encoding")

    def menus(self, seen):
        dates = sum(b for b, z in zip(self.flags, seen, strict=True) if z is None)
        return {"I": self.identity, "D": dates, "B": self.identity | dates}

    def name(self, bit):
        if bit & self.identity:
            i, j = self.edges[bit.bit_length() - 1]
            return f"I({i},{j})"
        return f"D({self.flags.index(bit)})"

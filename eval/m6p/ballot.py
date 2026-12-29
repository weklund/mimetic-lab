"""A group draws a mode, then voters decide simultaneously on every other stayer."""

from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from math import prod

PEOPLE = (0, 1, 2)
SETS = tuple(range(8))
RULES = "VDWA"
FAVORITE = dict(V=1, D=2, W=4, A=0)
B = (F(1, 8), F(1, 4), F(1, 2))
S = (F(0), F(1, 8), F(1, 4), F(1, 2))
H = (F(0), F(1, 2), F(1))
GRID = tuple(product(B, S, H))
EXITS = tuple(product((F(0), F(1, 4), F(1, 2), F(3, 4), F(1)), repeat=3))
PAIRS = tuple(combinations(RULES, 2))
NO_VOTE = (F(1),) + (F(0),) * 7


def members(mask):
    return tuple(i for i in PEOPLE if mask & (1 << i))


def rates(stay, rule, b, s):
    marked = stay & FAVORITE[rule] or stay
    return {i: b + s * F(bool(marked & (1 << i)), marked.bit_count())
            for i in members(stay)}


def choices(voter, rates_by_person, shared):
    """Enumerate a voter's exclusion votes as a subset and its probability."""
    targets = [i for i in rates_by_person if i != voter]
    if shared:
        edges = sorted({F(0), F(1), *(rates_by_person[i] for i in targets)})
        for lo, hi in zip(edges, edges[1:]):
            yield sum(1 << i for i in targets if rates_by_person[i] > lo), hi-lo
    else:
        for bits in product((False, True), repeat=len(targets)):
            positions = tuple(zip(targets, bits, strict=True))
            p = prod(rates_by_person[i] if vote else 1-rates_by_person[i]
                     for i, vote in positions)
            if p:
                yield sum(1 << i for i, vote in positions if vote), p


def outcome(stay, votes):
    """Votes in ascending stayer order. No ballot if fewer than two stay."""
    voters = members(stay)
    if len(voters) < 2 or len(votes) != len(voters):
        raise ValueError("expected one ballot per eligible voter")
    count = [0, 0, 0]
    for i, vote in zip(voters, votes, strict=True):
        if vote & ~stay or vote & (1 << i):
            raise ValueError("ineligible or self vote")
        for j in members(vote):
            count[j] += 1
    return sum(1 << j for j in voters if 2 * count[j] > len(voters) - 1)


@cache
def directed(stay, rule, b, s, shared):
    if stay.bit_count() < 2:
        return NO_VOTE
    p = rates(stay, rule, b, s)
    mass = [F(0)] * 8
    for draw in product(*(choices(i, p, shared) for i in members(stay))):
        votes, probabilities = zip(*draw, strict=True)
        mass[outcome(stay, votes)] += prod(probabilities)
    return tuple(mass)


@cache
def distribution(stay, rule, b, s, h):
    separate = directed(stay, rule, b, s, False)
    shared = directed(stay, rule, b, s, True)
    return tuple((1-h)*u + h*v for u, v in zip(separate, shared, strict=True))


def coarsen(law, key):
    mass = defaultdict(F)
    for mask, p in enumerate(law):
        mass[key(mask)] += p
    return tuple(mass[i] for i in range(4))


def counts(law):
    return coarsen(law, int.bit_count)


def names(law):
    # Residual symbol at 0, singletons at 1, 2 and 3.
    return coarsen(law, lambda m: m.bit_length() if m.bit_count() == 1 else 0)


def inclusion(law):
    return tuple(sum(law[m] for m in SETS if m & (1 << i)) for i in PEOPLE)


def accuracy(laws):
    """Bayes accuracy. Every column is one observation, including missing names."""
    if set(laws) != set(RULES):
        raise ValueError("need all four rules")
    return sum(map(max, zip(*laws.values(), strict=True))) / len(RULES)


def tv(a, b):
    return sum(abs(x-y) for x, y in zip(a, b, strict=True)) / 2


def gap(margins):
    return margins["V"][0] - max(margins[r][0] for r in "DWA")


@cache
def roster_weights(profile):
    """Independent exits before any ballots."""
    return tuple(prod(1-e if stay & (1 << i) else e for i, e in enumerate(profile))
                 for stay in SETS)


def observe(weights, conditional):
    """Conditional laws indexed by stayer mask. Return the exclusion law alone."""
    return tuple(sum(w*p for w, p in zip(weights, col, strict=True) if w)
                 for col in zip(*conditional, strict=True))

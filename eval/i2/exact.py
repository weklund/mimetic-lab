"""Exact probabilities for the locked three-person experiments.

Every trial contains independent groups from a single generator. A triple is
chronological. The evaluator never sees the generator, latent signal or tickets.
"""

from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import comb, lcm
from typing import NamedTuple

from eval.i1.exact import integrated

RULES = "CJHSDW"
N = 512
BUDGETS = (32, 64, 128, 256, 512)
PATHS = tuple(product((0, 1), repeat=3))


def require(condition, key):
    if not condition:
        raise ValueError(f"I2 check failed at {key}")


def probability(rule, path):
    a, b, c = path
    if rule == "J":
        return Q(7, 9)*integrated(3, sum(path)) + Q(2, 9)*Q(1, 8)
    if rule in "HS":
        # Integrate over the position of the person who sees the signal perfectly.
        positions = (1,) if rule == "H" else (0, 1, 2)
        return sum(Q(1, 2)*Q(1+(path[i] == path[(i+1) % 3]), 3) *
                   Q(1+(path[i] == path[(i+2) % 3]), 3) for i in positions)/len(positions)
    if rule == "D":
        return Q(1, 2)*Q(1+(a == b), 3)*Q(1+(b == c), 3)
    rate = {"C": Q(1, 3), "W": Q(1, 6)}[rule]
    return Q(1, 2)*((1-rate)/2 + rate*(a == b))*((1-rate)/2 + rate*(b == c))


def categories(rule):
    """Mass of unanimous, adjacent split and alternating split respectively."""
    masses = [Q(0)]*3
    for x in PATHS:
        index = 0 if x[0] == x[1] == x[2] else 1 if x[0] != x[2] else 2
        masses[index] += probability(rule, x)
    require(sum(masses) == 1, rule)
    return masses


def weights(probs):
    den = lcm(*(p.denominator for p in probs))
    return [int(p*den) for p in probs], den


def decision(m, a):
    """Return twice the forced C probability, then C/J/unresolved as 0/1/2."""
    num, den = 3**m << a, 5**m
    return (int(num >= den) + int(num > den),
            0 if num >= 19*den else 1 if den >= 19*num else 2)


class Calls(NamedTuple):
    forced_c: Q
    call_c: Q
    call_j: Q
    unresolved: Q

    @property
    def coverage(self):
        return 1-self.unresolved


@cache
def conditional(m):
    return [(comb(m, a), *decision(m, a)) for a in range(m+1)]


@cache
def curve(masses, limit=N):
    """First sum all ordered splits for each m. Then insert the unanimous groups."""
    (u, adjacent, alternating), den = weights(masses)
    by_m = []
    for m in range(limit+1):
        sums = [0]*4
        for a, (mult, forced, call) in enumerate(conditional(m)):
            w = mult*adjacent**a*alternating**(m-a)
            sums[0] += forced*w
            sums[1+call] += w
        require(sum(sums[1:]) == (adjacent+alternating)**m, ("split", m))
        by_m.append(sums)
    result = {}
    for n in range(1, limit+1):
        sums = [0]*4
        for m in range(n+1):
            w = comb(n, m)*u**(n-m)
            for j, value in enumerate(by_m[m]):
                sums[j] += w*value
        d = den**n
        require(sum(sums[1:]) == d, ("call", n))
        result[n] = Calls(Q(sums[0], 2*d), *(Q(x, d) for x in sums[1:]))
    return result


def recovery():
    laws = {r: [probability(r, x) for x in PATHS] for r in RULES}
    require(laws["C"] == laws["H"] == laws["D"] and laws["S"] == laws["J"], "aliases")
    for k in range(4):
        tally = [sum(p for p, x in zip(laws[r], PATHS, strict=True) if sum(x) == k)
                 for r in "CJ"]
        require(tally[0] == tally[1], ("tally", k))
    return {r: curve(tuple(categories(r))) for r in RULES}


def balanced(curves, n):
    return (curves["C"][n].forced_c+1-curves["J"][n].forced_c)/2


def selective(curves, n):
    c, j = curves["C"][n], curves["J"][n]
    return min(c.call_c, j.call_j) >= Q(4, 5) and max(c.call_j, j.call_c) <= Q(1, 20)


@cache
def cutoff(m):
    """Smallest rejecting K, or m+1 when even all matches cannot reject."""
    tail = 0
    for k in range(m, -1, -1):
        new = tail+comb(m, k)
        if 20*new > 2**m:
            require(20*tail <= 2**m, ("conditional size", m))
            return k+1
        tail = new
    raise ArithmeticError("Invalid null mass")


def trial_probabilities(rule):
    discord = sum(probability(rule, x) for x in PATHS if x[0] != x[1])
    # Random display is fair conditional on discord. An independent vote
    # therefore agrees half the time, even if it tracks the earlier signal.
    rate = {"C": Q(1, 3), "W": Q(1, 6)}.get(rule, Q(0))
    q = (1+rate)/2
    return 1-discord, discord*q, discord*(1-q)


def exact_power(probs, n):
    """Sum over informative counts m and matching counts k, including m=0."""
    (zero, yes, no), den = weights(probs)
    num = 0
    for m in range(n+1):
        tail = sum(comb(m, k)*yes**k*no**(m-k) for k in range(cutoff(m), m+1))
        num += comb(n, m)*zero**(n-m)*tail
    return Q(num, den**n)


def probes():
    cache_by_law = {}
    for rule in RULES:
        probs = trial_probabilities(rule)
        if probs not in cache_by_law:
            cache_by_law[probs] = {n: exact_power(probs, n) for n in BUDGETS}
    return {r: cache_by_law[trial_probabilities(r)] for r in RULES}

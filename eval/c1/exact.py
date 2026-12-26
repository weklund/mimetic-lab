"""Integrate the six Bernoulli flags and both looks, independently of sampling.

All probability calculations here are rational. Physical ID order changes which
uniforms produce each choice, but never the marginal probabilities.
"""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product

from .model import CELLS


@lru_cache(None)
def weights():
    contexts = list(product((0, 1), repeat=6))
    return [(Q(1+a, 1+ab), Q(1+c, 1+bc), Q(1+b, 1+ab), Q(1+c, 1+ac))
            for a, b, c, ab, ac, bc in contexts]


@lru_cache(None)
def rates(left, right, reverse=False):
    first = second = Q(0)
    for row in weights():
        x, y = row[2:] if reverse else row[:2]
        x, y = left*x, right*y
        first += x / (12+x+y)
        second += y / (12+x+y)
    return first / len(weights()), second / len(weights())


def expected(cell, config):
    rule, history, access, guide = cell
    tracks = {"neutral": (), "goal": ("F", "T", "D", "M"),
              "skill": ("F", "T"), "unrelated": ("F",)}
    attention = Q(1, 2)
    if rule in tracks[history]:
        q = Q(str(config.focus))
        attention = q if guide == "A" else 1-q
    attribution = attention if access == "blocked" or (access, rule) == ("outage", "D") else Q(0)
    lost = 1 + int(access in ("blocked", "outage"))
    multiplier = Q(str(config.salience)) if (history != "neutral" and rule == "L") else Q(1)
    a, c = (lost*multiplier, lost) if guide == "A" else (lost, lost*multiplier)
    plain = rates(a, c)
    obstacle = rates(config.obstacle*a, c)
    pa, pc = [(1-attribution)*x + attribution*y for x, y in zip(plain, obstacle, strict=True)]
    return dict(look_A=attention, perceive_A=attribution, name_A=pa, name_C=pc, abstain=1-pa-pc)


def integrate(config):
    return {cell: expected(cell, config) for cell in CELLS}


def reverse_rates():
    b, c = rates(1, 1, True)
    return dict(name_B=b, name_C=c, abstain=1-b-c)

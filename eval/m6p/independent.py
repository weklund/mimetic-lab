"""Independent probability calculations for rosters of two or three voters."""

from itertools import combinations
from math import prod


def member_rates(stay, rule, b, s):
    people = tuple(i for i in range(3) if stay >> i & 1)
    favored = "VDWA".index(rule)
    return {i: b + (s * int(i == favored) if favored in people else s / len(people))
            for i in people}


def invert(stay, rule, b, s, h):
    """At these sizes strict majority requires every other vote.

    First compute P(all of T are excluded), then use inclusion-exclusion
    to remove the cases in which additional people were excluded.
    """
    rates = member_rates(stay, rule, b, s)
    if len(rates) < 2:
        return (1,) + (0,) * 7
    supersets = {}
    for k in range(len(rates) + 1):
        for targets in combinations(rates, k):
            separate = prod(rates[i] ** (len(rates)-1) for i in targets)
            shared = prod(min((rates[i] for i in targets if voter != i), default=1)
                          for voter in rates)
            supersets[sum(2**i for i in targets)] = (1-h)*separate + h*shared
    return tuple(sum(p * (-1)**(t.bit_count() - m.bit_count())
                     for t, p in supersets.items() if t & m == m) for m in range(8))


def exposure(profile):
    """P(i stays and at least one other stays)."""
    return tuple((1-e) * (1-prod(x for j, x in enumerate(profile) if j != i))
                 for i, e in enumerate(profile))


def marginal_terms(rule, b, s):
    """A person needs one other vote in a pair and two on the full roster."""
    return {stay: {i: p ** (stay.bit_count() - 1)
                   for i, p in member_rates(stay, rule, b, s).items()}
            for stay in (3, 5, 6, 7)}


def by_person(profile, terms):
    """Condition on i staying, then consider the other two people's decisions."""
    result = []
    for i, e in enumerate(profile):
        j, k = (x for x in range(3) if x != i)
        u, v = profile[j], profile[k]
        result.append((1-e) * ((1-u)*v*terms[7-2**k][i] + u*(1-v)*terms[7-2**j][i]
                               + (1-u)*(1-v)*terms[7][i]))
    return tuple(result)

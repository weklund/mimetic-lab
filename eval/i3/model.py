"""I3 selection is based entirely on the history before the random sign."""

import numpy as np

from eval.c3k.benchmark import PAIRS, transition, vote
from eval.c3m.benchmark import advance, after_thirty
from eval.i2.exact import require
from eval.i2.transfer import ARMS, RESPONSES, ROUTES, panels

POLICIES = ("uniform", "close", "strong")
DELIVERY = (100, 50)
GRID = np.arange(101)


def settings():
    for rule in RESPONSES:
        for route in ROUTES:
            kernel = transition(rule, route)
            for arm in ARMS:
                mass, _ = after_thirty(kernel, arm)
                for _ in range(30, 78):
                    mass = advance(mass, kernel)
                require(abs(mass.sum()-1) < 1e-11 and mass.min() >= 0, "history mass")
                yield (rule, route, arm), strata(rule, route, mass)


def strata(rule, route, mass):
    """Four |h| strata for offers, then the natural pairs.

    Each row holds unconditional mass, delivered match and mismatch mass,
    and nonblank mass if the ordinary routed ballot is shown instead.
    """
    older, opposed = panels(route)
    ordinary = PAIRS[np.arange(len(mass)) % 9, 1-int(route[0])]
    group = np.where(opposed, 4, abs(older))
    # Keep the SIGN of the older sum and default ballot until after voting.
    index = (group*7 + (older+3))*3 + (ordinary+1)
    weights = np.bincount(index, weights=mass, minlength=105).reshape(5, 7, 3)
    response = {x: vote(rule, x, -1) for x in range(-4, 5)}
    result = np.zeros((5, 4))
    for h in range(-3, 4):
        pos, neg = response[h+1], response[h-1]
        match = (pos[0]+neg[2])/2
        miss = (pos[2]+neg[0])/2
        for default in (-1, 0, 1):
            nonblank = 1-response[h+default][1]
            result += weights[:, h+3, default+1, None]*[1., match, miss, nonblank]
    return result


def allocation(policy, mass):
    """Rows are offer percentages, columns are |h|. Cost is equal in expectation."""
    budget = GRID[:, None]/100
    if policy == "uniform":
        return np.broadcast_to(budget, (len(GRID), 4))
    if policy not in ("close", "strong"):
        raise ValueError(policy)
    order = np.arange(4) if policy == "close" else np.arange(3, -1, -1)
    left = budget[:, 0]*mass.sum()
    out = np.zeros((len(GRID), 4))
    for i in order:
        if mass[i] > 0:
            out[:, i] = np.clip(left/mass[i], 0, 1)
            left = np.maximum(left-mass[i], 0)
    # Avoid residual roundoff on the last fully covered stratum.
    out[-1] = 1
    return out


def outcomes(groups, weights, delivery):
    """Rows are (offer, match, mismatch). Natural displays always arrive."""
    offered = weights @ groups[:4]
    rate = delivery/100
    # A failed offer is scored against a fair sign independent of the default
    # response. Half of its nonblank mass contributes to each outcome.
    fallback = (1-rate)*offered[:, 3]/2
    yes = groups[4, 1]+rate*offered[:, 1]+fallback
    no = groups[4, 2]+rate*offered[:, 2]+fallback
    return offered[:, 0], yes, no

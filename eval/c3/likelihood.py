"""Candidate likelihoods. No access to generator implementation, labels or seeds."""

from functools import lru_cache
from math import log2
from typing import NamedTuple

import numpy as np

from .design import LABELS, PATHS, START


def opening_lead(opening):
    """The imposed opening contributes no vote under silence."""
    try:
        return {"A": 1, "C": -1, "-": 0}[opening]
    except KeyError as error:
        raise ValueError(f"invalid opening {opening!r}") from error


def shifts(rule, w, prefix, likelihood):
    # The policies are evaluated independently of C2's simulator.
    d = opening_lead(w.opening) + prefix.count("A") - prefix.count("C") + 3*w.side
    u = int(w.opening == "A") + prefix.count("A") + 3*int(w.side == 1)
    k = d if w.named else 0
    q = 2 * w.act
    emphasis = .6 * w.guide * u if w.blocked else 0
    m = d + (emphasis if w.lesson == "goal" else 0)
    if rule == "I":
        evidence = {"none": 0, "copies": 1, "independent": 3}[w.panel] * w.side
        return evidence + log2(likelihood[0] / likelihood[1]), 0
    return {
        "O": (0, 0), "M": (m, 0), "F": (d + emphasis, 0), "S": (0, 2*w.rise),
        "Q": (0, q), "A": (0, -2*w.ally), "K": (0, k),
        "MK": (m/2, k/2), "QK": (0, (q+k)/2),
    }[rule]


def local(rule, w, gain, length):
    """Conditional emission tables indexed by local prefix, ballot, two reports and H."""
    results = {}
    for_history = np.array([[2, 1], [1, 2]], dtype=float) / 3

    def visit(prefix, likelihood):
        private, public = shifts(rule, w, prefix, likelihood)
        # Sum the two signal-specific joint probabilities before multiplying across voters.
        joint = np.zeros((3, 4, 2))
        for i, signal in enumerate((1, -1)):
            odds = 2. ** (signal + w.act)
            updated = odds * 2. ** (gain * private)
            final = updated * 2. ** (gain * public)
            a = .1 + .8 * odds / (1 + odds)
            b = .1 + .8 * updated / (1 + updated)
            reports = np.array([(1-a)*(1-b), (1-a)*b, a*(1-b), a*b])
            votes = np.array([final, 1., 2 * final**.5])
            votes /= votes.sum()
            joint += votes[:, None, None] * reports[None, :, None] * for_history[i]
        marginal = joint.sum(axis=1)
        for j, ballot in enumerate("AC-"):
            child = prefix + ballot
            results[child] = joint[j], marginal[j]
            if len(child) < length:
                # The voter sees earlier ballots only, irrespective of the analyst's data.
                visit(child, likelihood * marginal[j])

    visit("", np.ones(2))
    return results


class Law(NamedTuple):
    path: np.ndarray     # path index
    tally: np.ndarray    # 5 * A count + C count
    joint: np.ndarray    # path, turn, report pair, H (one conditional factor)


@lru_cache(None)
def law(rule, scene, graph, gain):
    start = START[graph]
    kernels = local(rule, scene, gain, max(i+1-j for i, j in enumerate(start)))
    path = np.empty(81)
    tally = np.zeros(25)
    joint = np.empty((81, 4, 4, 2))
    for n, votes in enumerate(PATHS):
        mass = np.ones(2)
        for i, first in enumerate(start):
            factor, marginal = kernels[votes[first:i+1]]
            joint[n, i] = factor
            mass *= marginal
        # One common H for all voters, even across components.
        path[n] = mass.mean()
        tally[5*votes.count("A") + votes.count("C")] += path[n]
    return Law(path, tally, joint)


def probability(model, view, obs):
    """obs is one projected group per row, with no label or case ID."""
    if view == "T":
        return model.tally[obs[:, 0]]
    if view in ("S", "V"):
        return model.path[obs[:, 0]]
    if view not in ("P", "D"):
        raise ValueError(view)
    joint = np.ones((len(obs), 2))
    for i in range(4):
        joint *= model.joint[obs[:, 0], i, obs[:, i+1]]
    return joint.mean(axis=1)


def classify(log_scores):
    if not np.isfinite(log_scores).all():
        raise ValueError("invalid likelihood")
    maximum = log_scores.max(axis=1, keepdims=True)
    mass = 1 / np.exp(log_scores - maximum).sum(axis=1)
    best = np.asarray(LABELS)[log_scores.argmax(axis=1)]
    return np.where(mass >= .8, best, "?")

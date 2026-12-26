"""Finite twelve-turn calculation. A complete four-vote block replaces the whole panel."""

import numpy as np

from eval.c2.model import response
from .design import LABELS, PATHS
from .generate import shifts

A = (PATHS == 1).sum(axis=1)
C = (PATHS == -1).sum(axis=1)
LEADER = np.sign(A-C)
EARLY = ((np.maximum(A, C) >= 2) & (np.maximum(A, C) <= 3) & (A != C))
STALL = (EARLY[:, None] & (np.maximum(A, C)[None, :] <= 2)
         & (LEADER[:, None]*LEADER[None, :] <= 0)
         & (A[:, None]+A[None, :] > 0) & (C[:, None]+C[None, :] > 0))


def accelerating(count):
    first = count[None, :, None]-count[:, None, None]
    second = count[None, None, :]-count[None, :, None]
    return (first > 0) & (second > first)


ACCEL = [accelerating(x) for x in (A, C)]


def transition(rule, scale, gain):
    """Conditional probabilities indexed by H, incoming panel and outgoing block."""
    rows = np.array([[response(s, float(d), 0, gain)[2:] for s in (1, -1)]
                     for d in shifts(rule, scale)])
    votes = (2*rows+rows[:, ::-1])/3
    prob = np.ones((2, 81, 81))
    for t in range(4):
        lead = PATHS[:, t:].sum(axis=1)[:, None]+PATHS[:, :t].sum(axis=1)
        ballot = np.where(PATHS[:, t] == 1, 0, np.where(PATHS[:, t] == -1, 1, 2))
        prob *= votes[lead+4, :, ballot].transpose(2, 0, 1)
    if np.max(abs(prob.sum(axis=2)-1)) > 1e-12:
        raise ValueError("transition mass")
    return prob


def summarize(prob, dose):
    opening = [0]*(4-abs(dose)) + [int(np.sign(dose))]*abs(dose)
    start = PATHS.tolist().index(opening)
    joint = np.zeros((81, 81, 81))
    for law in prob:
        joint += .5 * law[start, :, None, None]*law[:, :, None]*law[None, :, :]
    if abs(joint.sum()-1) > 1e-12:
        raise ValueError("path mass")
    block = np.stack([joint.sum(axis=ax) for ax in [(1, 2), (0, 2), (0, 1)]])
    turns = block @ (PATHS == 1)
    stalled = joint.sum(axis=2)[STALL].sum()
    end_a, end_c = (joint[:, :, PATHS.tolist().index([side]*4)] for side in (1, -1))
    same = np.where(LEADER[:, None] > 0, end_a, end_c)[STALL].sum()
    other = np.where(LEADER[:, None] > 0, end_c, end_a)[STALL].sum()
    return dict(turns=turns.ravel().tolist(), blocks=turns.sum(axis=1).tolist(),
                accel_A=joint[ACCEL[0]].sum(), accel_C=joint[ACCEL[1]].sum(),
                false_start=stalled, finish=(end_a+end_c).sum(), joint=same+other,
                return_joint=same, redirect_joint=other,
                conditional=(same+other)/stalled if stalled else None,
                return_given=same/stalled if stalled else None,
                redirect_given=other/stalled if stalled else None)


def point(x, minimum):
    if x is None:
        status = "stated"
    elif abs(x-minimum) < 1e-8:
        raise ValueError("requires high precision calculation")
    else:
        status = "reproduced" if x >= minimum else "refuted"
    return dict(estimate=x, minimum=minimum, status=status)


def direct():
    archive = {}
    for scale in ("rms", "mean"):
        for gain in (1., .75):
            for r in (*LABELS, "O"):
                law = transition(r, scale, gain)
                key = f"{scale}.{gain}.{r}"
                archive[key] = [summarize(law, d) for d in range(5)]

    def gap(rule, baseline, metric, margin, scale="rms"):
        a, b = [archive[f"{scale}.1.0.{r}"][1][metric] for r in (rule, baseline)]
        return point(None if a is None or b is None else 100*(a-b), margin)

    tests = {
        "L119": {r: gap(r, "R", "accel_A", 2) for r in ("V", "T")},
        "L120": {r: gap(r, "R", "conditional", 5) for r in ("V", "T")},
        "L121": {f"{s}.{r}": gap(r, "O", "accel_A", 1, s)
                 for s in ("rms", "mean") for r in ("U", "W", "R")},
    }
    return archive, tests

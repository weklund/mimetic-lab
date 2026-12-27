"""C3h uses new input streams with the C3g four-display ballot law."""

import numpy as np

from eval.c3d.model import PEOPLE, RULES, STEPS
from .schedule import USED

N = 16384
OPENINGS = ("primary", "split")


def cells(rule):
    # Assign the single schedule-independent control to the U job.
    if rule == "U":
        yield "O", "O"
    for panel in USED:
        yield panel, rule


def stream(opening, number):
    seed = np.random.SeedSequence([83191, OPENINGS.index(opening), number])
    return np.random.Generator(np.random.PCG64(seed))


def inputs(opening, n=N):
    u = stream(opening, 0).random((n, STEPS+1))
    h = np.where(u[:, 0] < .5, 1, -1).astype(np.int8)
    signals = (np.where(u[:, 1:] < 2/3, 1, -1) * h[:, None]).astype(np.int8)
    start = np.zeros((n, PEOPLE), dtype=np.int8)
    start[:, -1] = 1
    if opening == "split":
        order = stream(opening, 1).random(start.shape).argsort(axis=1, stable=True)
        start = np.array([1]*5 + [-1]*5 + [0]*2, dtype=np.int8)[order]
    return start, h, signals.T.copy()


def draws(opening, rule, n=N):
    number = 2 + ("O" + RULES).index(rule)
    return stream(opening, number).random((n, STEPS)).T.copy()

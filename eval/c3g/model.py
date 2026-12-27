"""C3g. Pair all schedules on the same inputs and within-rule ballot draws."""

import numpy as np

from eval.c3d.model import PEOPLE, RULES, STEPS, ballot, pressure

from .schedule import PANELS

N = 16384
OPENINGS = ("primary", "split")
CELLS = (("O", "O"),) + tuple((p, r) for p in PANELS for r in RULES)


def stream(opening, number):
    seed = np.random.SeedSequence([82166, OPENINGS.index(opening), number])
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


def simulate(rule, start, signals, uniform, ages):
    """Column PEOPLE+t holds the new vote. Lag PEOPLE would show the actor."""
    tape = np.empty((STEPS + PEOPLE, len(start)), dtype=np.int8)
    tape[:PEOPLE] = start.T
    lookup = pressure(rule, np.arange(-4, 5)*7/4, 4)
    for t in range(STEPS):
        col = PEOPLE + t
        y = signals[t].astype(float)
        if rule != "O":
            a, b, c, d = ages
            lead = tape[col-a] + tape[col-b] + tape[col-c] + tape[col-d]
            y += lookup[lead+4]
        tape[col] = ballot(y, uniform[t])
    return tape.T.copy()

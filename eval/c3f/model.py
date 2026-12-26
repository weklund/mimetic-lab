"""C3e choices with weight seven and precisely scheduled exposure."""

import numpy as np

from eval.c3d.model import PEOPLE, RULES, STEPS, ballot, pressure
from .schedule import PANELS

N = 16384
OPENINGS = ("primary", "split")
CELLS = (("O", "O"),) + tuple((p, r) for p in PANELS for r in RULES)


def stream(opening, number):
    seed = np.random.SeedSequence([81153, OPENINGS.index(opening), number])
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
    samples = stream(opening, 2).integers(0, 330, size=signals.shape, dtype=np.int32)
    phase = stream(opening, 3).integers(0, 4, size=n, dtype=np.int32)
    return start, h, signals.T.copy(), samples, phase


def draws(opening, rule, n=N):
    number = 4 + ("O" + RULES).index(rule)
    return stream(opening, number).random((n, STEPS)).T.copy()


def simulate(rule, start, signals, uniform, ages):
    groups = np.arange(len(start))
    tape = np.empty((STEPS+PEOPLE, len(start)), dtype=np.int8)
    tape[:PEOPLE] = start.T
    lookup = pressure(rule, np.arange(-4, 5)*7/4, 4)
    for t in range(STEPS):
        col = PEOPLE + t
        y = signals[t].astype(float)
        if rule != "O":
            # A signed index avoids wraparound at the end of a long tape.
            ix = col - ages[t].T.astype(np.intp)
            s = tape[ix, groups].sum(axis=0, dtype=np.int8)
            y += lookup[s+4]
        tape[col] = ballot(y, uniform[t])
    return tape.T.copy()


def survival_control():
    """At unanimity the four current positions always give magnitude seven."""
    for rule in "O" + RULES:
        for side in (-1, 1):
            for h in (-1, 1):
                shift = pressure(rule, np.array([side*7.]), 4)
                y = np.array([h, -h]) + shift
                a = 2**(side*y/2)
                p = a/(a+1/a+2)
                hold = ((2*p[0]+p[1])/3)**12
                if not 0 < hold < 1:
                    raise ValueError("Invalid probability")
                yield rule, int(side == h), float(hold)

"""C3i voting with a paired intervention on dependence between group directions."""

import hashlib
from pathlib import Path

import numpy as np

from eval.c3i.model import N, OPENINGS, RULES, events, simulate
from eval.c3i.routes import ROUTES, TICKS

HERE = Path(__file__).parent
ENVIRONMENTS = ("shared", "independent", "opposing")
ARMS = ("O", *ROUTES)


def uniform(opening, stream, n, width):
    seed = np.random.SeedSequence([85246, OPENINGS.index(opening), stream])
    return np.random.Generator(np.random.PCG64(seed)).random((n, width))


def inputs(opening, n=N):
    u = uniform(opening, 0, n, 2+2*TICKS)
    a, b = np.where(u[:, :2] < .5, 1, -1).astype(np.int8).T
    correct = np.where(u[:, 2:] < 2/3, 1, -1).astype(np.int8)
    start = np.zeros((n, 12), dtype=np.int8)
    if opening == "primary":
        start[:, -1] = 1
    elif opening == "split":
        order = uniform(opening, 1, n, 12).argsort(axis=1, stable=True)
        start = np.array([1]*5 + [-1]*5 + [0]*2, dtype=np.int8)[order]
    else:
        start[:] = [1, -1]*6
    return start, a, b, correct


def draws(opening, rule, n=N):
    return uniform(opening, 2+RULES.index(rule), n, 2*TICKS).T.copy()


def evidence(a, b, correct):
    for label, direction in zip(ENVIRONMENTS, (a, b, -a), strict=True):
        signs = correct.T.copy()
        signs[::2] *= a
        signs[1::2] *= direction
        yield label, (direction, signs)


def paths(rule, route, start, signals, u, same):
    # Simulate even the middle arm in full. Its identity is a check, not a shortcut.
    response = "O" if route == "O" else rule
    tapes = {key: simulate(response, start, signals[key][1], u, route)
             for key in ENVIRONMENTS}
    check_mixture(tapes, same)
    return tapes


def check_mixture(tapes, same):
    selected = np.where(same[:, None], tapes["shared"], tapes["opposing"])
    if not np.array_equal(tapes["independent"], selected):
        raise ValueError("Independent trajectory differs from its selected extreme")


def measure(path, a, direction, route):
    record, counts, curve = events(path, a, route)
    counts["aligned_a"] = counts.pop("aligned")
    # Target is zero on misses. Compare separately with each group direction.
    flags = record[:, 5]
    target = (flags & 1).astype(np.int8) - ((flags >> 1) & 1).astype(np.int8)
    aligned = target == direction
    flags[aligned] |= 64
    counts["aligned_b"] = int(aligned.sum())
    counts["sha256"] = hashlib.sha256(path[:, 12:].tobytes()).hexdigest()
    return record, counts, curve

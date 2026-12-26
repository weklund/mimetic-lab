"""One row per group. Each block of twelve positions is one visit per person."""

from functools import cache
from math import sqrt

import numpy as np

GROUPS, PEOPLE, STEPS = 8192, 12, 240
SETTINGS = ("primary", "split", "wide")
RULES = "UWRVT"
MEMORIES = ("rolling", "fading", "full")
ARMS = (("none", "O"),) + tuple((m, r) for m in MEMORIES for r in RULES)
DENOM = 5**10
# Chronological order. Integer dot products protect ties at zero and three.
FADE = np.array([4**j * 5**(10-j) for j in range(10, -1, -1)], dtype=np.int32)


def rng(setting, stream):
    seed = np.random.SeedSequence([79130, SETTINGS.index(setting), stream])
    return np.random.Generator(np.random.PCG64(seed))


def inputs(setting, groups=GROUPS):
    u = rng(setting, 0).random((groups, STEPS + 1))
    h = np.where(u[:, :1] < .5, 1, -1)
    signals = (h * np.where(u[:, 1:] < 2/3, 1, -1)).astype(np.int8)
    start = np.zeros((groups, PEOPLE), dtype=np.int8)
    start[:, -1] = 1
    if setting == "split":
        sides = np.array([1]*5 + [-1]*5 + [0]*2, dtype=np.int8)
        start = sides[rng(setting, 1).random(start.shape).argsort(axis=1, stable=True)]
    return start, signals


@cache
def scale(rule, last):
    # Squares of the unscaled magnitudes on integer calibration doses.
    squares = {"U": lambda k: 1, "W": lambda k: k, "R": lambda k: k*k,
               "V": lambda k: k**4, "T": lambda k: int(k >= 3)}
    return 2 * sqrt(last / sum(map(squares[rule], range(1, last + 1))))


def pressure(rule, lead, last):
    if rule == "O":
        return np.zeros_like(lead, dtype=float)
    q = np.abs(lead)
    if rule == "U":
        raw = np.sign(lead)
    elif rule == "W":
        raw = np.sign(lead) * np.sqrt(q)
    elif rule == "R":
        raw = lead
    elif rule == "V":
        raw = lead * q
    elif rule == "T":
        raw = np.sign(lead) * (q >= 3)
    else:
        raise ValueError(rule)
    return raw * scale(rule, last)


def exposure(others, memory):
    if memory == "rolling":
        return others[:, -4:].sum(axis=1, dtype=float)
    if memory == "fading":
        return (others @ FADE) / DENOM
    if memory == "full":
        return others.sum(axis=1, dtype=float)
    if memory == "none":
        return np.zeros(len(others))
    raise ValueError(memory)


def ballot(y, uniform):
    a, c = np.exp2(y / 2), np.exp2(-y / 2)
    z = a + c + 2
    return np.where(uniform < a/z, 1, np.where(uniform < (a+c)/z, -1, 0))


def simulate(setting, arm, start, signals):
    memory, rule = arm
    last = 11 if setting == "wide" else 4
    draws = rng(setting, 2 + ARMS.index(arm)).random(signals.shape)
    path = np.empty((len(start), PEOPLE + STEPS), dtype=np.int8)
    path[:, :PEOPLE] = start
    for t in range(STEPS):
        # At t the old position of the actor is exactly column t.
        next_col = t + PEOPLE
        d = exposure(path[:, t+1:next_col], memory)
        y = signals[:, t] + pressure(rule, d, last)
        path[:, next_col] = ballot(y, draws[:, t])
    return path

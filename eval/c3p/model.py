"""Paired C3p histories before the edit, timing interventions and 32 hybrids."""

from pathlib import Path

import numpy as np

from eval.c3m.model import ROUTES, assignments
from eval.c3o.model import RULES, lookup

HERE = Path(__file__).parent
SIZE, BLOCKS, DIRECT = 16384, 64, 32
N, M = SIZE*BLOCKS, SIZE*DIRECT
SEED, SCALE = 91340, 1_000_000
KEYS = tuple((r, v) for r in ROUTES for v in "AB")
ARMS = ("PF", "PS", "LF", "LS")
COLUMNS = ("B48", "B49", "B50", "EA", "EO", "LA", "LO")
MASKS = 32
POWERS = 9**np.arange(5, dtype="i4")


def inputs(rule, block, n=SIZE):
    def draw(stream, width):
        seed = np.random.SeedSequence([SEED, block, stream])
        return np.random.Generator(np.random.PCG64(seed)).random((n, width))
    private = np.where(draw(0, 240) < 2/3, 1, -1).astype("i1")
    private[:, 1::2] *= -1
    dates = np.array([6, 18, 6, 18], dtype="u1")+6*(draw(6, 4) >= .5).astype("u1")
    return private.T.copy(), draw(1+RULES.index(rule), 240).T.copy(), dates


def evolve(start, first, last, route, noise, cdf, plan):
    """Start with six published pairs. Sample both new ballots before overriding."""
    signals, draws, _ = noise
    tape = np.empty((12+2*(last-first+1), start.shape[1]), dtype="i1")
    tape[:12] = start
    offsets = np.array([[-2*age+(g ^ int(bit))
                         for age, bit in zip((1, 2, 4, 5), route, strict=True)]
                        for g in (0, 1)])
    for t in range(first, last+1):
        i, j = 12+2*(t-first), 2*(t-1)
        lead = tape[i+offsets].sum(axis=1, dtype="i1")
        key = lead+4+9*(signals[j:j+2] == 1)
        u = draws[j:j+2]
        tape[i:i+2] = 2*(u < cdf[0][key]).astype("i1")-(u < cdf[1][key])
        for g in (0, 1):
            if (t, g) in plan:
                value, mask = plan[t, g]
                tape[i+g] = np.where(mask, value, tape[i+g])
    return tape


def prefix(background, voter, route, noise, cdf):
    plan = assignments(background+voter+"R", noise[2])
    start = np.ones((12, len(noise[2])), dtype="i1")
    for g in (0, 1):
        start[10+g] = plan[0, g][0]
    return evolve(start, 1, 47, route, noise, cdf, plan)[10:]


def edit(cut, order):
    """Rows 4:6 were cast at 44 (age 4), rows 6:8 at 45 (age 3)."""
    sign = {"F": -1, "S": 1}[order]
    result = cut.copy()
    result[4:6] = sign
    result[6:8] = -sign
    return result


def controlled(cut, route, noise, cdf):
    plan = {(t, g): (0, True) for t in (48, 50) for g in (0, 1)}
    return evolve(cut, 48, 51, route, noise, cdf, plan)


def control(f, s):
    if not (np.array_equal(f[:4], s[:4]) and np.array_equal(f[8:12], s[8:12])
            and np.all(f[4:6] == -1) and np.all(f[6:8] == 1)
            and np.array_equal(f[4:6], s[6:8]) and np.array_equal(f[6:8], s[4:6])):
        raise ValueError("Timing swap")
    if any(np.any(tape[i:i+2]) for tape in (f, s) for i in (12, 16)):
        raise ValueError("Override")
    if not np.array_equal(f[14:16], s[14:16]) or not np.array_equal(f[8:20], s[8:20]):
        raise ValueError("Control at 49 or 51")


def outcomes(tape):
    pairs = tape.reshape(79, 2, -1)
    prefix = pairs.sum(axis=1, dtype="i1").cumsum(axis=0, dtype="i2")
    lead = prefix[6:]-prefix[:-6]
    a, o = lead == -12, lead == 12
    b = (pairs[6:] == -1).sum(axis=1, dtype="u1")
    values = [x[i:i+12].sum(axis=0, dtype="u1") for i in (5, 61) for x in (a, o)]
    return (np.column_stack([*b[:3], *values]),
            np.column_stack([x.sum(axis=1, dtype="i8") for x in (a, o, b)]))


def encode(cut):
    """Base 9, newest pair least significant. +1, blank, -1 map to 0,1,2."""
    code = np.zeros(cut.shape[1], dtype="i4")
    for a, b in cut.reshape(6, 2, -1):
        code = 9*code+4-3*a-b
    return code


def hybrids(p, l, value):
    """Subset bit zero chooses the newest P pair in place of L's."""
    codes = np.empty((MASKS, len(p)), dtype="i4")
    codes[0] = l % 9**5
    for i, power in enumerate(POWERS):
        delta = ((p//power) % 9-(l//power) % 9)*power
        k = 1 << i
        codes[k:2*k] = codes[:k]+delta
    return value[codes]


def moments(x):
    # Each integer dot product is at most 16384 * 500000**2 < 2**53.
    if x.shape[1] > SIZE or np.max(np.abs(x)) > SCALE//2:
        raise ValueError("Moment support")
    floats = x.astype("f8")
    return x.sum(axis=1, dtype="i8"), (floats @ floats.T).astype("i8")

"""C3o. Freeze the roster after 47 and transplant age-matched pairs before 48."""

from pathlib import Path

import numpy as np

from eval.c3d.model import RULES, pressure
from eval.c3m.model import ROUTES, simulate as natural

HERE = Path(__file__).parent
BLOCKS, SIZE = 16, 16384
N = BLOCKS*SIZE
ARMS = ("P", "L") + tuple(f"{s}{k}" for k in range(1, 6) for s in "PL") + ("HA", "HO")
FIELDS = ("EA", "EO", "LA", "LO", "B")
CUT, END = 47, 120


def inputs(rule, block, size=SIZE):
    def draw(stream, count):
        seed = np.random.SeedSequence([90500, block, stream])
        return np.random.Generator(np.random.PCG64(seed)).random((size, count))
    private = np.where(draw(0, 240) < 2/3, 1, -1).astype("i1")
    private[:, 1::2] *= -1
    dates = np.array([6, 18, 6, 18], dtype="u1") + 6*(draw(6, 4) >= .5).astype("u1")
    return private.T.copy(), draw(1+RULES.index(rule), 240).T.copy(), dates


def transplant(p, l, arm):
    """Inputs are the 12 ballots at ticks 42..47, oldest first."""
    if arm not in ARMS:
        raise ValueError(arm)
    if arm in ("HA", "HO"):
        result = l.copy()
        result[6:8] = -1 if arm == "HA" else 1
        result[:2] = -result[6:8]
    else:
        base, donor = (p, l) if arm[0] == "P" else (l, p)
        result = base.copy()
        if len(arm) == 2:
            index = -2*int(arm[1])
            result[index:] = donor[index:]
    return result


def lookup(rule):
    y = np.tile(pressure(rule, np.arange(-4, 5)*1.75, 4), 2) + np.repeat([-1, 1], 9)
    plus, minus = np.exp2(y/2), np.exp2(-y/2)
    z = plus + minus + 2
    return plus/z, (plus+minus)/z


def extend(start, route, signals, uniform, cdf):
    tape = np.empty((12+2*(END-CUT), start.shape[1]), dtype="i1")
    tape[:12] = start
    offsets = np.array([[-2*age+(g ^ int(bit))
                         for age, bit in zip((1, 2, 4, 5), route, strict=True)]
                        for g in (0, 1)])
    for t in range(CUT+1, END+1):
        i, j = 12+2*(t-CUT-1), 2*(t-1)
        lead = tape[i+offsets].sum(axis=1, dtype="i1")
        key = lead+4+9*(signals[j:j+2] == 1)
        z = uniform[j:j+2]
        tape[i:i+2] = 2*(z < cdf[0][key]).astype("i1") - (z < cdf[1][key])
    return tape


def events(tape):
    pairs = tape.reshape(-1, 2, tape.shape[1])
    prefix = pairs.sum(axis=1, dtype="i1").cumsum(axis=0, dtype="i2")
    roster = prefix[6:]-prefix[:-6]  # First row is tick 48.
    a, o = roster == -12, roster == 12
    new = (pairs[6:] == -1).sum(axis=1, dtype="u1")
    columns = [v[t-48:t-48+12].sum(axis=0, dtype="u1") for t in (53, 109) for v in (a, o)]
    counts = np.column_stack([v.sum(axis=1, dtype="i8") for v in (a, o, new)])
    return np.column_stack(columns+[new[1]]), counts


def controls(arm, path, saved):
    if arm in ("P", "L", "HA"):
        saved[arm] = path
    if arm in ("P5", "L5"):
        other = "L" if arm == "P5" else "P"
        if not np.array_equal(path[2:], saved[other][2:]):
            raise ValueError("Five-pair control")
    if arm == "HO":
        ha = saved["HA"]
        if not (np.array_equal(ha[2:6], path[2:6]) and np.array_equal(ha[8:14], path[8:14])
                and np.array_equal(ha[:2], path[6:8]) and np.array_equal(ha[6:8], path[:2])):
            raise ValueError("Hidden control")

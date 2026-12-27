"""C3n paired trials. Reuse C3m's assignment calendar, extend voting to tick 240."""

from pathlib import Path

import numpy as np

from eval.c3d.model import RULES, pressure
from eval.c3m.model import ROUTES, assignments

HERE = Path(__file__).parent
ARMS = ("PAR", "LAR", "PBR", "LBR")
BLOCKS, SIZE, TICKS = 16, 16384, 240
N = BLOCKS*SIZE
WINDOWS = {"E": (36, 47), "L": (109, 120), "X": (229, 240)}
STATES = "AOD"
FIELDS = tuple(w+s for w in WINDOWS for s in STATES) + ("AA", "OO")
DEN = (12,)*9 + (1, 1)


def inputs(rule, block, n=SIZE):
    def draw(stream, width):
        seed = np.random.SeedSequence([89417, block, stream])
        return np.random.Generator(np.random.PCG64(seed)).random((n, width))
    private = np.where(draw(0, 2*TICKS) < 2/3, 1, -1).astype("i1")
    private[:, 1::2] *= -1
    dates = np.array([6, 18, 6, 18], dtype="u1") + 6*(draw(6, 4) >= .5).astype("u1")
    return private.T.copy(), draw(1+RULES.index(rule), 2*TICKS).T.copy(), dates


def simulate(rule, route, arm, private, u, dates):
    if arm not in ARMS or route not in ROUTES:
        raise ValueError("Unknown arm or route")
    plan = assignments(arm, dates)
    tape = np.ones((12+2*TICKS, len(dates)), dtype="i1")
    for g in (0, 1):
        tape[10+g] = plan[0, g][0]
    offsets = np.array([[-2*age+(g ^ int(bit))
                         for age, bit in zip((1, 2, 4, 5), route, strict=True)]
                        for g in (0, 1)])
    # Tabulate the same inverse CDF as C3m for two signals and nine panel sums.
    y = np.tile(pressure(rule, np.arange(-4, 5)*1.75, 4), 2) + np.repeat([-1, 1], 9)
    a, c = np.exp2(y/2), np.exp2(-y/2)
    plus, nonblank = a/(a+c+2), (a+c)/(a+c+2)
    for t in range(1, TICKS+1):
        i = 2*t-2
        lead = tape[12+i+offsets].sum(axis=1, dtype="i1")
        key = lead+4+9*(private[i:i+2] == 1)
        pair = ((u[i:i+2] < plus[key]).astype("i1")*2 -
                (u[i:i+2] < nonblank[key]).astype("i1"))
        if t <= 30 and t % 6 == 0:
            for g in (0, 1):
                if (t, g) in plan:
                    vote, mask = plan[t, g]
                    pair[g] = np.where(mask, vote, pair[g])
        tape[12+i:14+i] = pair
    return tape


def events(tape):
    """Return 11 bytes per world. Last two are first labels A=0, O=1, neither=2."""
    pairs = tape.reshape(-1, 2, tape.shape[1]).sum(axis=1, dtype="i1")
    prefix = pairs.cumsum(axis=0, dtype="i2")
    roster = prefix[6:]-prefix[:-6]
    side = np.where(roster == -12, 0, np.where(roster == 12, 1, 2)).astype("u1")
    counts, first = [], []
    for window, (start, end) in WINDOWS.items():
        selected = side[start-1:end]
        counts.extend((selected == i).sum(axis=0, dtype="u1") for i in range(3))
        if window in ("E", "L"):
            # argmax returns zero in an all-divided window, whose first entry is 2.
            index = (selected != 2).argmax(axis=0)
            first.append(selected[index, np.arange(side.shape[1])])
    curves = np.column_stack([(side == i).sum(axis=1) for i in range(3)])
    return np.column_stack(counts+first), curves


def summarize(rows):
    if (np.any(rows[:, 9:] > 2) or
            np.any(rows[:, :9].reshape(-1, 3).sum(axis=1) != 12)):
        raise ValueError("Invalid partition")
    joint = np.bincount(rows[:, 9]*3+rows[:, 10], minlength=9).reshape(3, 3)
    return dict(counts=dict(zip(FIELDS[:9], map(int, rows[:, :9].sum(axis=0)), strict=True)),
                joint=joint.tolist())


def outcomes(rows):
    early, late = rows[:, 9:].T
    return np.column_stack((rows[:, :9], (early == 0) & (late == 0),
                            (early == 1) & (late == 1))).astype("i2")

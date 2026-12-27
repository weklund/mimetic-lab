"""C3m. Calendar assignments override a free ballot only on its owner's turn."""

from pathlib import Path

import numpy as np

from eval.c3d.model import RULES, ballot, pressure

HERE = Path(__file__).parent
N, TICKS = 65536, 120
ROUTES = ("0000", "1100", "0011")
ARMS = ("K", "AZ", "BZ", "AR", "BR", "LAZ", "LBZ", "LAR", "LBR",
        "PAZ", "PBZ", "PAR", "PBR", "SZ", "SR", "IZ", "IR")
FIELDS = ("E", "P", "L", "O", "M", "S", "during")
DEN = dict(zip(FIELDS, (12, 12, 12, 1, 1, 120, 24), strict=True))


def inputs(rule, n=N):
    def draw(stream, cols):
        seed = np.random.SeedSequence([88362, stream])
        return np.random.Generator(np.random.PCG64(seed)).random((n, cols))
    signals = np.where(draw(0, 240) < 2/3, 1, -1).astype("i1")
    signals[:, 1::2] *= -1
    dates = np.array([6, 18, 6, 18], dtype="u1") + 6*(draw(6, 4) >= .5).astype("u1")
    return signals.T.copy(), draw(1+RULES.index(rule), 240).T.copy(), dates


def assignments(arm, dates):
    """Return only assigned turns. Each value is (public vote, row mask)."""
    if arm not in ARMS:
        raise ValueError(arm)
    out = {(0, g): (1, True) for g in (0, 1)}
    if arm == "K":
        return out
    value = 0 if arm[-1] == "Z" else -1
    both = arm[0] in "SI"
    for g in ((0, 1) if both else ("AB".index(arm[-2]),)):
        if arm[0] != "L":
            out[0, g] = (value, True)
        if arm[0] in "LPSI":
            out[30, g] = (value, True)
        if arm[0] in "PSI":
            source = 0 if arm[0] == "S" else g
            for i, t in enumerate((6, 12, 18, 24)):
                out[t, g] = (value, dates[:, 2*source+i//2] == t)
    return out


def simulate(rule, route, arm, signals, uniform, dates):
    plan = assignments(arm, dates)
    tape = np.ones((12+2*TICKS, len(dates)), dtype="i1")
    for g in (0, 1):
        tape[10+g] = plan[0, g][0]
    offsets = np.array([[-2*age+(g ^ int(bit))
                         for age, bit in zip((1, 2, 4, 5), route, strict=True)]
                        for g in (0, 1)])
    lookup = pressure(rule, np.arange(-4, 5)*1.75, 4)
    for t in range(1, TICKS+1):
        i = 2*t-2
        lead = tape[12+i+offsets].sum(axis=1, dtype="i1")
        pair = ballot(signals[i:i+2]+lookup[lead+4], uniform[i:i+2])
        if t <= 30 and t % 6 == 0:
            for g in (0, 1):
                if (t, g) in plan:
                    vote, mask = plan[t, g]
                    pair[g] = np.where(mask, vote, pair[g])
        tape[12+i:14+i] = pair
    return tape.T.copy()


def events(tape):
    pairs = tape.reshape(len(tape), -1, 2)
    prefix = pairs.sum(axis=2, dtype="i1").cumsum(axis=1, dtype="i2")
    roster = prefix[:, 6:] - prefix[:, :-6]
    divided = abs(roster) < 12
    released = roster[:, 35:95]
    alternative = (pairs[:, 6:] == -1).sum(axis=2, dtype="u1")
    record = np.column_stack((
        divided[:, 5:17].sum(axis=1), divided[:, 35:47].sum(axis=1),
        divided[:, 108:120].sum(axis=1), (released == 12).any(axis=1),
        (released == -12).any(axis=1), alternative[:, 35:95].sum(axis=1),
        divided[:, 5:29].sum(axis=1))).astype("u1")
    curves = np.column_stack(((roster == 12).sum(axis=0), (roster == -12).sum(axis=0),
                              alternative.sum(axis=0, dtype=np.int64)))
    return record, curves

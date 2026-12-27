"""C3l. A single forced pair, then sixty ordinary paired ballots."""

from pathlib import Path

import numpy as np

from eval.c3d.model import RULES, ballot, pressure

HERE = Path(__file__).parent
N, TICKS = 65536, 60
ROUTES = ("0000", "1100", "0011")
VOTES = {"K": 1, "Z": 0, "R": -1}
ARMS = tuple(a+b for a in VOTES for b in VOTES)
FIELDS = ("early", "original", "alternative", "neither", "ever", "end_plus", "end_minus")


def inputs(rule, n=N):
    def draw(stream):
        seed = np.random.SeedSequence([87321, stream])
        return np.random.Generator(np.random.PCG64(seed)).random((n, 2*TICKS))
    signals = np.where(draw(0) < 2/3, 1, -1).astype("i1")
    signals[:, 1::2] *= -1
    return signals.T.copy(), draw(1+RULES.index(rule)).T.copy()


def simulate(rule, route, arm, signals, uniforms):
    tape = np.ones((12+2*TICKS, signals.shape[1]), dtype="i1")
    tape[10:12] = [[VOTES[c]] for c in arm]
    offsets = np.array([[-2*age + (g ^ int(bit))
                         for bit, age in zip(route, (1, 2, 4, 5), strict=True)]
                        for g in (0, 1)])
    lookup = pressure(rule, np.arange(-4, 5)*1.75, 4)
    for i in range(0, 2*TICKS, 2):
        lead = tape[12+i+offsets].sum(axis=1, dtype=np.int8)
        y = signals[i:i+2] + lookup[lead+4]
        tape[12+i:14+i] = ballot(y, uniforms[i:i+2])
    return tape.T.copy()


def first(mask):
    return np.where(mask.any(axis=1), mask.argmax(axis=1)+1, TICKS+1)


def events(tape):
    # Each sum includes the newly completed tick and the five preceding pairs.
    pairs = tape.reshape(len(tape), -1, 2).sum(axis=2, dtype=np.int8)
    sums = pairs.cumsum(axis=1, dtype=np.int16)
    total = sums[:, 6:] - sums[:, :-6]
    plus, minus = total == 12, total == -12
    p, m = first(plus), first(minus)
    terminal = plus[:, -1].astype("i1") - minus[:, -1]
    record = np.column_stack((p, m, terminal)).astype("i1")
    def cumulative(times):
        return np.bincount(times, minlength=TICKS+2)[1:TICKS+1].cumsum()
    curve = np.column_stack((
        cumulative(np.where(p < m, p, TICKS+1)),
        cumulative(np.where(m < p, m, TICKS+1)),
        cumulative(p), cumulative(m), plus.sum(axis=0), minus.sum(axis=0)))
    return record, curve


def outcomes(record):
    p, m, terminal = record.T
    return dict(early=(p < m) & (p <= 12), original=p < m, alternative=m < p,
                neither=(p == TICKS+1) & (m == TICKS+1), ever=m <= TICKS,
                end_plus=terminal == 1, end_minus=terminal == -1)

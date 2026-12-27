"""Interleave groups A and B in the tape. Both read only completed ticks."""

import numpy as np

from eval.c3d.model import RULES, ballot, pressure
from .routes import AGES, LOCAL, ROUTES, TICKS, TWIST

N = 32768
OPENINGS = ("primary", "split", "opposed")


def cells(rule):
    if rule == "U":
        yield "O", "O"
    for route in ROUTES:
        yield route, rule


def stream(opening, k):
    seed = np.random.SeedSequence([84216, OPENINGS.index(opening), k])
    return np.random.Generator(np.random.PCG64(seed))


def inputs(opening, n=N):
    u = stream(opening, 0).random((n, 2*TICKS+1))
    h = np.where(u[:, 0] < .5, 1, -1).astype(np.int8)
    signals = h[:, None] * np.where(u[:, 1:] < 2/3, 1, -1)
    start = np.zeros((n, 12), dtype=np.int8)
    if opening == "primary":
        start[:, -1] = 1
    elif opening == "split":
        order = stream(opening, 1).random(start.shape).argsort(axis=1, stable=True)
        start = np.array([1]*5 + [-1]*5 + [0]*2, dtype=np.int8)[order]
    else:
        start[:, ::2], start[:, 1::2] = 1, -1
    return start, h, signals.T.astype(np.int8, order="C")


def draws(opening, rule, n=N):
    return stream(opening, 2+("O"+RULES).index(rule)).random((n, 2*TICKS)).T.copy()


def simulate(rule, start, signals, uniform, route):
    offsets = np.array([[-2*j + (g ^ int(bit)) for bit, j in zip(route, AGES, strict=True)]
                        for g in (0, 1)]) if rule != "O" else None
    tape = np.empty((12+2*TICKS, len(start)), dtype=np.int8)
    tape[:12] = start.T
    lookup = pressure(rule, np.arange(-4, 5)*1.75, 4)
    for t in range(TICKS):
        i = 2*t
        col = 12+i
        y = signals[i:i+2].astype(float)
        if offsets is not None:
            lead = tape[col+offsets].sum(axis=1, dtype=np.int8)
            y += lookup[lead+4]
        tape[col:col+2] = ballot(y, uniform[i:i+2])
    return tape.T.copy()


def rolling(values):
    sums = values.cumsum(axis=1, dtype=np.int16)
    return sums[:, 6:] - sums[:, :-6]


def first(mask):
    return np.where(mask.any(axis=1), mask.argmax(axis=1)+1, TICKS+1).astype("u1")


def events(path, h, route):
    a, b = path[:, ::2], path[:, 1::2]
    left, right = rolling(a), rolling(b)
    same = abs(left+right) == 12
    opposite = abs(left-right) == 12
    hit, opposed = first(same), first(opposite)
    time_a, time_b = first(abs(left) == 6), first(abs(right) == 6)
    component = np.full(len(h), 255, dtype="u1")
    if route == LOCAL:
        component = opposed
    elif route == TWIST:
        sign = np.where(np.arange(a.shape[1]) % 2, -1, 1).astype(np.int8)
        component = first(abs(rolling((a-b)*sign)) == 12)
    target = np.where(hit <= TICKS, np.sign(left[np.arange(len(h)), hit.clip(max=TICKS)-1]), 0)
    # Seven successive unanimous ticks cannot change sides during that run.
    t = np.arange(1, TICKS+1)
    breaks = np.maximum.accumulate(np.where(same, 0, t), axis=1)
    sustained = (t-breaks >= 7).any(axis=1)
    flags = ((target == 1)*1 + (target == -1)*2 + (target == h)*4 +
             sustained*8 + same[:, -1]*16 + opposite[:, -1]*32)
    record = np.column_stack((hit, opposed, time_a, time_b, component, flags)).astype("u1")
    ever, rival = hit <= TICKS, opposed <= TICKS
    values = dict(hit=ever, opposed=rival, opposed_only=rival & ~ever,
                  hit_first=rival & (hit < opposed), opposed_first=ever & (opposed < hit),
                  internal_a=time_a <= TICKS, internal_b=time_b <= TICKS,
                  both_internal=(time_a <= TICKS) & (time_b <= TICKS),
                  alex=target == 1, casey=target == -1, aligned=target == h,
                  sustained=sustained, terminal=same[:, -1], terminal_opposed=opposite[:, -1])
    totals = {k: int(v.sum()) for k, v in values.items()}
    if route in (LOCAL, TWIST):
        totals["component_opposed"] = int((component <= TICKS).sum())
    curves = np.stack((same.sum(axis=0), (hit[:, None] <= t).sum(axis=0),
                       opposite.sum(axis=0), (opposed[:, None] <= t).sum(axis=0)), axis=1)
    return record, totals, curves

"""Cross which standing positions enter a ballot with their combined weight."""

from itertools import combinations
from math import fsum

import numpy as np

from eval.c3d.model import PEOPLE, RULES, STEPS, ballot, pressure

N = 16384
OPENINGS = ("primary", "split")
PANELS = tuple(f"{p}{w}" for p in "ASR" for w in (4, 7, 11)) + ("C",)
CELLS = (("O", "O"),) + tuple((p, r) for p in PANELS for r in RULES)
SAMPLES = np.array(list(combinations(range(11), 4)), dtype=np.intp)


def stream(opening, number):
    seed = np.random.SeedSequence([80141, OPENINGS.index(opening), number])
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
    sample = stream(opening, 2).integers(0, 330, size=signals.shape, dtype=np.int32)
    return start, h, signals.T.copy(), sample.T.copy()


def draws(opening, rule, n=N):
    number = 3 + ("O" + RULES).index(rule)
    return stream(opening, number).random((n, STEPS)).T.copy()


def lead(panel, signed):
    """The argument is the raw signed sum, before clipping or rescaling."""
    if panel == "O":
        return np.zeros_like(signed, dtype=float)
    if panel == "C":
        return np.clip(signed, -4, 4).astype(float)
    size = 11 if panel[0] == "A" else 4
    return np.asarray(signed, dtype=float) * int(panel[1:]) / size


def visible(panel, others, selections, cols):
    """Rows are the eleven others, oldest first. Columns are groups."""
    if panel == "O":
        return np.zeros(len(cols), dtype=np.int8)
    if panel[0] == "S":
        return others[SAMPLES[selections].T, cols].sum(axis=0, dtype=np.int8)
    slots = others[-4:] if panel[0] == "R" else others
    return slots.sum(axis=0, dtype=np.int8)


def simulate(panel, rule, start, signals, sample, uniform):
    n = len(start)
    tape = np.empty((STEPS + PEOPLE, n), dtype=np.int8)
    tape[:PEOPLE] = start.T
    hist = np.zeros(12, dtype=np.int64)
    cols = np.arange(n)
    # A signed sum takes only 23 values. Evaluate each response once per cell.
    lookup = pressure(rule, lead(panel, np.arange(-11, 12)), 4)
    for t in range(STEPS):
        # Oldest position t belongs to the actor. It drops out on this visit.
        s = visible(panel, tape[t+1:t+PEOPLE], sample[t], cols)
        hist += np.bincount(np.abs(s), minlength=12)
        tape[t+PEOPLE] = ballot(signals[t] + lookup[s+11], uniform[t])
    return tape.T.copy(), hist


def exposure_summary(panel, rule, hist):
    doses = lead(panel, np.arange(12))
    def average(values):
        return round(fsum(float(v)*int(c) for v, c in zip(values, hist, strict=True))
                     / int(hist.sum()), 10)
    return dict(raw_abs=hist.tolist(), mean_abs_lead=average(doses),
                mean_abs_pressure=average(pressure(rule, doses, 4)))


def outcomes(path, h):
    # A net lead of magnitude twelve is possible only at whole-group unanimity.
    delta = path[:, PEOPLE:] - path[:, :-PEOPLE]
    total = delta.cumsum(axis=1, dtype=np.int16)
    total += path[:, :PEOPLE].sum(axis=1, keepdims=True, dtype=np.int16)
    now = np.abs(total) == PEOPLE
    ever = np.logical_or.accumulate(now, axis=1)
    hit = ever[:, -1].copy()
    time = np.where(hit, now.argmax(axis=1) + 1, STEPS+1)
    target = np.where(hit, np.sign(total[np.arange(len(path)), time.clip(max=STEPS)-1]), 0)
    # Thirteen consecutive unanimous readings imply a hit plus twelve more
    # visits on the same side. Opposite unanimous states cannot be adjacent.
    t = np.arange(1, STEPS+1, dtype=np.int16)
    broken = np.maximum.accumulate(np.where(now, 0, t), axis=1)
    sustained = (t - broken > PEOPLE).any(axis=1)
    summary = dict(hit=hit, time=time, sustained=sustained, alex=target == 1,
                   casey=target == -1, aligned=target == h, by12=time <= PEOPLE,
                   terminal=now[:, -1].copy())
    return summary, np.stack([now.sum(axis=0), ever.sum(axis=0)], axis=1)


def survival(panel, rule, side, h):
    """Confirming a unanimous side leaves the next actor's exposure unchanged."""
    seen = 11 if panel[0] in "AC" else 4
    d = lead(panel, np.array([seen * side]))
    y = np.array([h, -h]) + pressure(rule, d, 4)
    a = 2 ** (y * side / 2)
    p = a / (a + 1/a + 2)
    return float(((2*p[0] + p[1]) / 3)**PEOPLE)


def check_controls():
    for rule in RULES:
        for side in (-1, 1):
            for h in (-1, 1):
                for w in (4, 7, 11):
                    panels = [f"{p}{w}" for p in "ASR"] + (["C"] if w == 4 else [])
                    values = {survival(p, rule, side, h) for p in panels}
                    if len(values) != 1 or not 0 < values.pop() < 1:
                        raise ValueError("Unequal conditional survival")

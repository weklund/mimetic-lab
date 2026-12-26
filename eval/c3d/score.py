"""Count whole-population events, retaining non-convergent paths."""

from math import log, sqrt

import numpy as np

from eval.feasibility import contrast_bounds
from .model import GROUPS, PEOPLE, RULES, STEPS

MISS = STEPS + 1
TIME = np.arange(1, MISS)
LIMITS = dict(L131=.1, L132=.05, L133=.1, L134=12, L135=.1,
              L136=.05, L137=.05, L138=.1, L139=.05, L140=.05)


def first(mask):
    return np.where(mask.any(axis=1), mask.argmax(axis=1) + 1, MISS)


def counts(path, side):
    # A replacement removes the entry exactly one round earlier.
    active = (path == side).astype(np.int8)
    change = active[:, PEOPLE:] - active[:, :-PEOPLE]
    initial = active[:, :PEOPLE].sum(axis=1, keepdims=True, dtype=np.int16)
    return initial + change.cumsum(axis=1, dtype=np.int16)


def events(path, split=False):
    a, c = (counts(path, side) for side in (1, -1))
    ta, tc = first(a == PEOPLE), first(c == PEOPLE)
    time = np.minimum(ta, tc)
    hit = time < MISS
    now = (a == PEOPLE) | (c == PEOPLE)
    # Opposite unanimities cannot be adjacent under a single replacement.
    last_break = np.maximum.accumulate(np.where(now, 0, TIME), axis=1)
    stable = TIME - last_break > PEOPLE
    eligible = time <= STEPS - PEOPLE
    held_first = (stable & (TIME == time[:, None] + PEOPLE)).any(axis=1)
    a8, c8 = first(a >= 8), first(c >= 8)
    lead_a = a8 < c8
    eight = np.minimum(a8, c8)
    support = np.where(lead_a[:, None], a, c)
    collapse = ((TIME > eight[:, None]) & (TIME < time[:, None]) &
                (support <= 6)).any(axis=1)
    roster = path.reshape(len(path), -1, PEOPLE)
    changed = ((roster.max(axis=1) == 1) & (roster.min(axis=1) == -1)).any(axis=1)
    result = dict(hit=hit, alex=ta < tc, casey=tc < ta, time=time,
                  by12=time <= PEOPLE, frozen=now[:, PEOPLE-1], terminal=now[:, -1],
                  sustained=stable.any(axis=1), eligible=eligible,
                  first_broke=eligible & ~held_first, reached8=eight < MISS,
                  failed=collapse, recovered=collapse & hit,
                  returned=collapse & hit & (lead_a == (ta < tc)),
                  redirected=collapse & hit & (lead_a != (ta < tc)),
                  unresolved=collapse & ~hit, changed=changed)
    if not split:
        a4, c4 = first(a >= 4), first(c >= 4)
        four = np.minimum(a4, c4)
        middle = np.where(a4 < c4, a8, c8)
        finished = hit & ((a4 < c4) == (ta < tc))
        result.update(finished=finished,
                      accelerated=finished & (time - middle < middle - four))
    curves = np.stack([a, c, now, time[:, None] <= TIME]).sum(axis=1)
    return result, curves


def score(cells):
    """Average families within each index and take paired differences."""
    def pick(event, rule=None, memory="full", setting="primary"):
        if rule == "O":
            memory = "none"
        return np.mean([cells[setting, memory, r][event] for r in rule or RULES], axis=0)

    def memory_gain(setting, other):
        return pick("hit", setting=setting) - pick("hit", memory=other, setting=setting)

    return dict(L131=memory_gain("primary", "rolling"),
                L132=memory_gain("primary", "fading"),
                L133=pick("terminal") - pick("frozen"),
                L134=pick("time", "R") - pick("time", "V"),
                L135=pick("sustained", "V") - pick("sustained", "R"),
                L136=pick("accelerated", "V") - pick("accelerated", "R"),
                L137=pick("sustained", "R") - pick("sustained", "O"),
                L138=memory_gain("split", "rolling"),
                L139=memory_gain("wide", "rolling"),
                L140=pick("recovered"))


def bounds(claim):
    values = (1, MISS) if claim == "L134" else (0, 1)
    control = (0,) if claim == "L140" else values
    return contrast_bounds(values, control, LIMITS[claim])


def verdict(claim, values):
    b = bounds(claim)
    if (b["excluded"] or values.shape != (GROUPS,) or not np.isfinite(values).all()
            or values.min() < b["lower"] or values.max() > b["upper"]):
        raise ValueError(f"Invalid scores for {claim}")
    width = (b["upper"] - b["lower"]) * sqrt(log(400) / (2 * GROUPS))
    estimate = float(values.mean())
    lo, hi = estimate - width, estimate + width
    status = ("reproduced" if lo >= b["minimum"] else
              "refuted" if hi < b["minimum"] else "stated")
    return dict(minimum=b["minimum"], estimate=estimate, lower=lo, upper=hi, status=status)

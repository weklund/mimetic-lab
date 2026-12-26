"""Schedules specify how old each of the four displayed positions is."""

from itertools import combinations

import numpy as np

from eval.c3d.model import PEOPLE, STEPS

FIXED = {"F0": (1, 4, 6, 9), "F2": (1, 2, 8, 9), "F3": (1, 2, 3, 4)}
TEMPLATES = np.array([FIXED["F3"], (1, 6, 7, 8)], dtype=np.uint8)
SAMPLES = 11 - np.array(list(combinations(range(11), 4)), dtype=np.uint8)
PANELS = ("F0", "F2", "D0", "D2", "F3", "D3", "S", "FA", "FB", "DA", "DB")
FOLLOW = STEPS - (PEOPLE - 1)


def lags(panel, phase, samples):
    """Rows are turns, columns are groups. The last axis indexes the slots."""
    if panel == "S":
        return SAMPLES[samples.T]
    if panel not in PANELS:
        raise ValueError(panel)
    delay = 2 if panel.startswith("D") else 0
    if panel[1].isdigit():
        base = np.array(FIXED["F"+panel[1]], dtype=np.uint8)
        return np.broadcast_to(base + delay, (STEPS, len(phase), 4))
    # Offset by delay as well as adding it to each lag so the same vote
    # gets the same four appearances two turns later.
    clock = (np.arange(STEPS)[:, None] - delay + phase) % 4
    index = clock % 2 if panel[1] == "A" else clock // 2
    return TEMPLATES[index] + delay


def histogram(values, length):
    return np.bincount(values.ravel(), minlength=length).tolist()


def diagnostics(ages):
    """Measure actual posts shared, never a coincidence of target or slot."""
    if ages.shape[0] != STEPS or ages.shape[-1] != 4 or ages.min() < 1 or ages.max() > 11:
        raise ValueError("Invalid age or panel shape")
    masks = np.zeros(ages.shape[:2], dtype=np.uint16)
    for slot in range(4):
        masks |= np.left_shift(1, ages[:, :, slot]-1, dtype=np.uint16)
    if not np.all(np.bitwise_count(masks) == 4):
        raise ValueError("Duplicate position")
    overlap = np.bitwise_count(masks[1:] & (masks[:-1] << 1))
    # For generated vote i, test whether panel i+j displays age j.
    first = np.zeros((FOLLOW, ages.shape[1]), dtype=np.uint8)
    appearances = np.zeros_like(first)
    for j in range(11, 0, -1):
        shown = (masks[j:j+FOLLOW] & (1 << (j-1))) != 0
        appearances += shown
        first[shown] = j
    return dict(lags=histogram(ages, 12), overlap=histogram(overlap, 5),
                first=histogram(first, 12), appearances=histogram(appearances, 12))


def check_schedules():
    """Before sampling, check each construction over all four starting phases."""
    phase = np.arange(4)
    for suffix in "023AB":
        fast, slow = (lags(speed+suffix, phase, None) for speed in "FD")
        if not np.array_equal(fast[:-2]+2, slow[2:]):
            raise ValueError(f"Delay mismatch for {suffix}")
        for group in phase:
            for delay, a in ((0, fast), (2, slow)):
                part = a[:, group:group+1]
                measured = diagnostics(part)
                if (measured["first"][delay+1] != FOLLOW or
                        measured["appearances"][4] != FOLLOW):
                    raise ValueError("Incorrect first appearance or count")
                if suffix.isdigit() and measured["overlap"][int(suffix)] != STEPS-1:
                    raise ValueError("Incorrect fixed overlap")
                if not suffix.isdigit():
                    first_cycle = [set(t-row.astype(int)) for t, row in enumerate(part[:5, 0])]
                    total = sum(len(x & y) for x, y in zip(first_cycle, first_cycle[1:]))
                    if total != {"A": 2, "B": 6}[suffix]:
                        raise ValueError("Incorrect rotating overlap")
    for speed in "FD":
        a, b = (lags(speed+suffix, phase, None) for suffix in "AB")
        if not np.array_equal(np.sort(a, axis=0), np.sort(b, axis=0)):
            raise ValueError("Rotating templates unbalanced")
        x, y = (lags(speed+suffix, phase, None) for suffix in "02")
        for fn in (np.min, np.mean, np.max):
            if fn(x) != fn(y):
                raise ValueError("Unmatched fixed ages")

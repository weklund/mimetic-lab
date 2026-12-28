"""Synthetic operating characteristics at the 31 frozen design points."""

from collections import Counter

import numpy as np

from .analysis import WEIGHTS, contrast, naive
from .design import OUTCOMES, Reply, require, sizes

SEED = 106601
TRIALS = 16_384
BATCH = 128
RATES = {
    "flat": (35, 35, 35, 35),
    "common": (35, 45, 35, 45),
    "audience": (35, 35, 35, 45),
    "weak": (35, 35, 35, 40),
    "strong": (35, 35, 35, 50),
    "private_drop": (35, 25, 35, 35),
    "less_abstention": (35, 35, 35, 45),
    "high_abstention": (15, 15, 15, 25),
    "illustration": (35, 33, 35, 45),
    "block_null": (35, 45, 35, 45),
    "block_gap": (35, 35, 35, 45),
    "loss": (35, 35, 35, 45),
    "selective": (35, 35, 35, 35),
    "outage": (35, 35, 35, 45),
}
GRID = ([(case, 3200, 16) for case in RATES]
        + [(case, n, 16) for case in ("audience", "block_gap")
           for n in (800, 1600, 3904, 4800, 6880, 12800)]
        + [("weak", 6880, 16), ("weak", 12800, 16), ("illustration", 3904, 16),
           ("block_gap", 3200, 8), ("block_gap", 3200, 32)])
EVENTS = ("positive", "negative", "reject", "coverage", "equivalent", "joint",
          "naive_positive", "naive_negative", "naive_undefined")


def truth(case):
    return .08 if case == "outage" else int(np.dot(RATES[case], WEIGHTS["gap"]))/100


def ballots(rng, case, n, k, batch):
    """Return outcome codes and display flags for trial × block × source × arm × seat."""
    blocks, m = sizes(n, k)
    shape = (batch, blocks, 2, 4, m)

    def draw():
        return rng.integers(0, 100, shape, dtype=np.uint8)

    def sign(readers):
        return 2*rng.integers(0, 2, (batch, blocks, readers, 1, 1), dtype=np.int16) - 1

    p = np.array(RATES[case], dtype=np.int16)[:, None]
    abstain = 65 if case == "high_abstention" else 30
    if case == "less_abstention":
        abstain = np.array([30, 30, 30, 20])[:, None]
    if case in ("block_null", "block_gap"):
        p = p + np.array([2, -2])[:, None, None] + 3*sign(1) + 2*sign(2)
        p[..., 3:4, :] += 15*sign(1)
    failures = np.zeros(shape, dtype=bool)
    if case == "outage":
        failures[..., 1::2, :] = draw()[..., 1::2, :] < 20
        p = np.where(failures, p[::2].repeat(2, axis=0), p)
    require((p >= 0).all() and (p + abstain <= 100).all(), "invalid probabilities")
    u = draw()
    # Codes follow OUTCOMES. Use one categorical draw, including explicit abstention.
    code = (u >= p).astype(np.uint8)
    code += (code == 1) & (u < p + abstain)
    if case == "loss":
        code[draw() < 5] = 3
    if case == "selective":
        eligible = (code != 0) == (np.array(WEIGHTS["gap"])[:, None] > 0)
        code[eligible & (draw() < 20)] = 3
    return code, failures


def replies(seats, code, failures):
    """Decode one trial into observer records, reversing A and B for B nominations."""
    result = {}
    for s, value, failed in zip(seats, code.flat, failures.flat, strict=True):
        choices = (s.target, "B" if s.target == "A" else "A", *OUTCOMES[2:])
        result[s.observer] = Reply(choices[value], bool(failed))
    return result


def evaluate(code, k, d):
    """Same inference as the observer path, evaluated in batches."""
    target = (code == 0).sum(axis=(2, 4))
    missing = (code >= 3).sum(axis=(2, 4))
    args = (target, missing, k//2)
    _, _, lo, hi = contrast(*args, "gap")
    _, _, plo, phi = contrast(*args, "private", .90)
    valid, _, nlo, nhi = naive(*args)
    positive, negative = lo > 0, hi < 0
    equivalent = (plo > -.05) & (phi < .05)
    return dict(positive=positive, negative=negative, reject=positive | negative,
                coverage=(lo <= d) & (d <= hi), equivalent=equivalent,
                joint=positive & equivalent, naive_positive=valid & (nlo > 0),
                naive_negative=valid & (nhi < 0), naive_undefined=~valid)


def simulate(index):
    case, n, k = GRID[index]
    seed = [SEED, index]
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed)))
    events = Counter()
    totals = np.zeros((4, 5), dtype=np.int64)
    failed = np.zeros(4, dtype=np.int64)
    for _ in range(TRIALS//BATCH):
        code, failures = ballots(rng, case, n, k, BATCH)
        for key, values in evaluate(code, k, truth(case)).items():
            events[key] += int(values.sum())
        by_arm = np.moveaxis(code, 3, 0).reshape(4, -1)
        for arm, values in enumerate(by_arm):
            totals[arm] += np.bincount(values, minlength=5)
        failed += failures.sum(axis=(0, 1, 2, 4))
    require((totals.sum(axis=1) == TRIALS*n//4).all(), "lost assignments")
    require(tuple(events) == EVENTS and events["reject"] == events["positive"] + events["negative"],
            "event mismatch")
    return dict(seed=seed, case=case, n=n, k=k, blocks=n//(2*k), truth=truth(case),
                trials=TRIALS, events=dict(events), outcomes=totals.tolist(), failures=failed.tolist())

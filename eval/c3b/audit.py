"""Post-reveal check of the published calls, independent of predict and score.

Use the C2 policies and explicitly sum all 16 latent signal histories per
group. Only the public design, masked observations and frozen calls are read.
"""

from dataclasses import asdict
import gzip
from itertools import product
from pathlib import Path

import numpy as np

from eval.c2.model import World, enumerate_world, response
from eval.c3.design import PATHS
from .design import ALL, ARMS, BLOCKS, BUDGETS, CUTOFFS, LABELS

ROOT = Path(__file__).parent
SIGNALS = tuple(product((0, 1), repeat=4))
BITS = np.array(list(product((0, 1), repeat=8)), dtype=bool)


def kernel(rule, scene, size):
    if rule not in ("R", "U"):
        bank = enumerate_world(rule, "audit", World(**asdict(scene)), 1, "sequential")["nodes"]

    def read(prefix):
        if rule not in ("R", "U"):
            return bank[prefix][1:]
        names = scene.opening + prefix
        margin = 3*scene.side + sum({"A": 1, "C": -1, "-": 0}[v] for v in names)
        pressure = margin if rule == "R" else max(-1, min(margin, 1))
        return [response(scene.act + s, pressure, 0, 1) for s in (1, -1)]

    factors = []
    for t in range(4):
        # The last component is a singleton for size three.
        state = np.array([read(path[t-t % size:t]) for path in PATHS])
        choices = ["AC-".index(path[t]) + 2 for path in PATHS]
        votes = state[np.arange(81), :, choices]
        p = state[:, None, :, :2]*.8 + .1
        reports = np.where(BITS[:, None, 2*t:2*t+2], p, 1-p).prod(axis=-1)
        factors.append((votes[:, None, :] * reports).transpose(2, 0, 1))
    joint = np.zeros((81, 256))
    for signals in SIGNALS:
        # Integrate out the shared fact before conditioning on observable data.
        prior = (2**signals.count(1) + 2**signals.count(0)) / 162
        joint += prior * np.prod([f[s] for f, s in zip(factors, signals)], axis=0)
    if abs(joint.sum()-1) >= 1e-11:
        raise ValueError("audit law does not sum to one")
    return np.log(joint.sum(axis=1)), np.log(joint)


def check(logs, frozen):
    order = np.argsort(logs, axis=-1)
    top, runner = order[:, -1], order[:, -2]
    row = np.arange(len(logs))
    best = logs[row, top]
    unique = best - logs[row, runner] > 1e-10
    total = np.exp(logs - best[:, None]).sum(axis=-1)
    unknown = len(LABELS)
    for k, c in enumerate(CUTOFFS):
        decision = np.where(unique & (1 >= c*total), top, unknown)
        if not np.array_equal(frozen[:, k], decision):
            raise ValueError("classifier audit mismatch")
    m, f = LABELS.index("M"), LABELS.index("F")
    diff = logs[:, m] - logs[:, f]
    pair = np.where(diff > 1e-10, m, np.where(diff < -1e-10, f, unknown))
    if not np.array_equal(frozen[:, -1], pair):
        raise ValueError("two-rule audit mismatch")


def audit(size, data, frozen):
    bank = {(r, w): kernel(r, w, size) for r in LABELS for w in ALL}
    for a, arm in enumerate(ARMS):
        blocks = np.zeros((len(data), 4, 2, len(LABELS)))
        for i, scene in enumerate(BLOCKS[arm]):
            paths, bits = data[:, a*96+i:(a+1)*96:24].transpose(2, 0, 1)
            for j, r in enumerate(LABELS):
                votes, joint = bank[r, scene]
                blocks[:, :, 0, j] += votes[paths]
                blocks[:, :, 1, j] += joint[paths, bits]
        for k, budget in enumerate(BUDGETS):
            scores = blocks[:, :budget//24].sum(axis=1)
            for view in (0, 1):
                check(scores[:, view], frozen[:, a, k, view])


def main():
    def read(name):
        with gzip.open(ROOT / name, "rb") as f:
            return np.frombuffer(f.read(), dtype=np.uint8)
    cases = read("observations.bin.gz").reshape(19968, 577)
    frozen = read("calls.bin.gz").reshape(19968, 3, 3, 2, 5)
    for index, size in enumerate((2, 3)):
        mask = cases[:, 0] == index
        if mask.sum() != 9984:
            raise ValueError("incomplete graph")
        audit(size, cases[mask, 1:].reshape(-1, 288, 2), frozen[mask])
    print("Confirmed", frozen[..., :4].size, "classification and",
          frozen[..., -1].size, "pairwise decisions")


if __name__ == "__main__":
    main()

"""Post-reveal audit of every frozen decision with the original C2 response code.

Integrate all 256 report patterns for each path. This cross-check has no import
from the prediction, generator or scoring modules and makes no new decisions.
"""

from dataclasses import asdict
import gzip
import json
from pathlib import Path

import numpy as np

from eval.c2.model import World, enumerate_world
from .design import LABELS, BASE, PROBES, PATHS

ROOT = Path(__file__).parent
BITS = np.unpackbits(np.arange(256, dtype=np.uint8)[:, None], axis=1)
TALLY = np.array([(p.count("A"), p.count("C")) for p in PATHS])
SAME_COUNT = (TALLY[:, None] == TALLY[None, :]).all(axis=2)


def integrate(rule, scene, size):
    bank = enumerate_world(rule, "audit", World(**asdict(scene)), 1, "sequential")["nodes"]
    # Array axes are public path, complete report pattern and common H.
    ballots = np.ones((81, 256, 2))
    for t in range(4):
        # Voters are ordered by component. Each component starts with an empty prefix.
        raw = np.array([bank[v[t-t % size:t]][1:] for v in PATHS])
        labels = ["AC-".index(v[t]) + 2 for v in PATHS]
        vote = raw[np.arange(81), :, labels]
        ratings = raw[:, None, :, :2]*.8 + .1
        prob = np.where(BITS[:, None, 2*t:2*t+2], ratings, 1-ratings).prod(axis=-1)
        ballots *= (prob * vote[:, None, :]) @ np.array([[2/3, 1/3], [1/3, 2/3]])
    joint = ballots.mean(axis=-1)
    path = joint.sum(axis=1)
    if abs(path.sum() - 1) >= 1e-11:
        raise ValueError("non-normalized audit law")
    return joint, path, SAME_COUNT @ path


def audit(graph, size, data, expected):
    ll = np.zeros((5, len(data), len(LABELS)))
    for j, rule in enumerate(LABELS):
        for i, scene in enumerate(BASE + PROBES):
            joint, path, counts = integrate(rule, scene, size)
            # Base groups 0..3 are shared. 4..7 are repeats. 8..11 are probes.
            for offset in ([i, i+4] if i < 4 else [i+4]):
                x, y = data[:, 3*offset:3*offset+3, :].transpose((2, 0, 1))
                if offset < 8:
                    ll[0, :, j] += np.log(counts[x]).sum(axis=1)
                    ll[1, :, j] += np.log(path[x]).sum(axis=1)
                    ll[2, :, j] += np.log(joint[x, y]).sum(axis=1)
                if offset < 4 or offset >= 8:
                    ll[3, :, j] += np.log(path[x]).sum(axis=1)
                    ll[4, :, j] += np.log(joint[x, y]).sum(axis=1)
    weights = np.exp(ll - ll.max(axis=2, keepdims=True))
    confident = weights.max(axis=2) >= .8 * weights.sum(axis=2)
    choice = np.where(confident, np.array(LABELS)[weights.argmax(axis=2)], "?")
    if not np.array_equal(choice.T, expected):
        raise ValueError(f"{graph} predictions differ from the freeze")
    print(graph, choice.size, "predictions confirmed")


def main():
    if json.loads((ROOT / "fit.json").read_text())["gain"] != 1:
        raise ValueError("this audit is for the published unit-gain fit")
    graphs, sample = [], []
    with gzip.open(ROOT / "observations.txt.gz", "rt") as f:
        for line in f:
            graph, *groups = line.split()
            graphs.append(graph)
            sample.append([(PATHS.index(x[:4]), int(x[4:], 2)) for x in groups])
    expected = np.array([line.split() for line in (ROOT / "predictions.txt").read_text().splitlines()])
    if expected.shape != (22528, 5) or set(graphs) != {"pairs", "triple"}:
        raise ValueError("incomplete audit")
    for graph, size in (("pairs", 2), ("triple", 3)):
        idx = np.array(graphs) == graph
        audit(graph, size, np.asarray(sample, dtype=np.int32)[idx], expected[idx])


if __name__ == "__main__":
    main()

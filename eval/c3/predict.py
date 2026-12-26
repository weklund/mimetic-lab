"""Fit on labeled calibration groups, then classify disjoint masked bundles."""

import gzip
import json
from math import fsum, log
from pathlib import Path

import numpy as np

from .design import ALIGNED, BASE, GRAPHS, LABELS, PATHS, PROBES, VIEWS
from .likelihood import classify, law, probability

INDEX = {s: i for i, s in enumerate(PATHS)}


def calibrate(lines):
    sample = [line.split() for line in lines]
    scores = {}
    for g in (.5, 1., 1.5):
        scores[g] = fsum(log(law(rule, ALIGNED[int(side)], "complete", g).path[INDEX[path]])
                         for rule, side, path in sample)
    gain = max(scores, key=lambda g: (scores[g], -g))
    return gain, [round(n, 6) for n in scores.values()]


def project(samples, view):
    """Remove outcomes excluded by each view before handing observations to inference."""
    cols = np.r_[0:12, 24:36] if view in ("V", "D") else np.arange(24)
    data = samples[:, cols, :]
    if view == "T":
        paths = data[:, :, 0]
        codes = np.array([5*p.count("A") + p.count("C") for p in PATHS])
        return codes[paths, None]
    if view in ("S", "V"):
        return data[:, :, :1].copy()
    return data


def predict(obs, graph, gain, view):
    scenes = BASE + (PROBES if view in ("V", "D") else BASE)
    scores = np.zeros((len(obs), len(LABELS)))
    for j, rule in enumerate(LABELS):
        for i, scene in enumerate(scenes):
            model = law(rule, scene, graph, gain)
            batch = obs[:, 3*i:3*i+3, :].reshape(-1, obs.shape[-1])
            values = probability(model, view, batch).reshape(-1, 3)
            scores[:, j] += np.log(values).sum(axis=1)
    return classify(scores)


def decode(group):
    if len(group) != 12 or not set(group[4:]) <= {"0", "1"}:
        raise ValueError("invalid observation")
    return (INDEX[group[:4]], *(int(group[i:i+2], 2) for i in range(4, 12, 2)))


def infer(root):
    gain, scores = calibrate((root / "calibration.txt").read_text().splitlines())
    batches = {g: [] for g in GRAPHS}
    positions = {g: [] for g in GRAPHS}
    with gzip.open(root / "observations.txt.gz", "rt") as f:
        for n, line in enumerate(f):
            graph, *groups = line.split()
            if len(groups) != 36:
                raise ValueError("wrong bundle size")
            positions[graph].append(n)
            batches[graph].append([decode(group) for group in groups])

    result = np.empty((sum(map(len, batches.values())), len(VIEWS)), dtype="U2")
    for graph, rows in batches.items():
        data = np.asarray(rows, dtype=np.uint8)
        for j, view in enumerate(VIEWS):
            result[positions[graph], j] = predict(project(data, view), graph, gain, view)
    fit = json.dumps(dict(gain=gain, calibration_log_likelihoods=scores)) + "\n"
    return fit, "".join(" ".join(row) + "\n" for row in result)


if __name__ == "__main__":
    directory = Path(__file__).parent
    fit, forecasts = infer(directory)
    (directory / "fit.json").write_text(fit)
    (directory / "predictions.txt").write_text(forecasts)

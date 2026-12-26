"""Blinded observation likelihoods for the twelve available policies."""

from dataclasses import replace
import gzip
from pathlib import Path

import numpy as np

from eval.c3.design import GRAPHS, PATHS, START
from eval.c3.likelihood import law, opening_lead
from .design import ALL, ARMS, BLOCKS, BUDGETS, CUTOFFS, LABELS, SCHEDULE

BITS = np.unpackbits(np.arange(256, dtype=np.uint8)[:, None], axis=1)
M, F = LABELS.index("M"), LABELS.index("F")
TIE = 1e-10
UNKNOWN = len(LABELS)


def leading_side(scene, graph):
    """Signal-marginal factors for U. Only the sign of the local lead matters."""
    joint = np.zeros((81, 4, 4, 2))
    for t, start in enumerate(START[graph]):
        d = np.array([p[start:t].count("A") - p[start:t].count("C") for p in PATHS])
        d += opening_lead(scene.opening) + 3*scene.side
        vote = np.array(["AC-".index(p[t]) for p in PATHS])
        for signal in (1, -1):
            x = scene.act + signal
            y = x + np.sign(d)
            a = .1 + .8/(1 + 2.**-x)
            b = .1 + .8/(1 + 2.**-y)
            reports = np.stack(((1-a)*(1-b), (1-a)*b, a*(1-b), a*b), axis=1)
            weights = np.stack((2.**(y/2), 2.**(-y/2), np.full(81, 2.)), axis=1)
            chosen = weights[np.arange(81), vote] / weights.sum(axis=1)
            conditional = np.array([2, 1] if signal == 1 else [1, 2]) / 3
            joint[:, t] += (reports * chosen[:, None])[:, :, None] * conditional
    return joint


def factors(rule, scene, graph):
    if rule == "U":
        return leading_side(scene, graph)
    if rule == "R":
        # Removing the history inputs from M gives exactly d privately.
        scene = replace(scene, lesson="none", guide=0, blocked=False)
        rule = "M"
    if rule == "I" and scene.panel == "random":
        # C3 has no random panel. To I alone it supplies exactly zero evidence.
        scene = replace(scene, panel="none", side=0)
    return law(rule, scene, graph, 1.).joint


def joint_table(rule, scene, graph):
    """All 81 ballot paths by 256 binary report strings. Average H once."""
    local = factors(rule, scene, graph)
    mass = np.ones((81, 256, 2))
    for t in range(4):
        codes = 2*BITS[:, 2*t] + BITS[:, 2*t+1]
        mass *= local[:, t][:, codes]
    return mass.mean(axis=2)


def log_tables(scene, graph):
    joint = np.stack([joint_table(r, scene, graph) for r in LABELS], axis=-1)
    if not (np.all(joint > 0) and np.allclose(joint.sum(axis=(0, 1)), 1, rtol=0, atol=1e-11)):
        raise ValueError("bad likelihood")
    return np.log(joint.sum(axis=1)), np.log(joint.reshape(-1, len(LABELS)))


def project(data, reports):
    paths = data[:, :, 0].astype(np.int32)
    return 256*paths + data[:, :, 1] if reports else paths


def classify(scores):
    """Four decisions and one paired comparison for every row."""
    top = scores.argmax(axis=1)
    best = scores.max(axis=1)
    gap = best - np.partition(scores, -2, axis=1)[:, -2]
    weight = 1 / np.exp(scores - best[:, None]).sum(axis=1)
    calls = [np.where((gap > TIE) & (weight >= c), top, UNKNOWN) for c in CUTOFFS]
    diff = scores[:, M] - scores[:, F]
    calls.append(np.where(np.abs(diff) <= TIE, UNKNOWN, np.where(diff > 0, M, F)))
    return np.stack(calls, axis=-1).astype(np.uint8)


def predict(codes, tables):
    # Observations are ordered by arm, then four blocks of 24. Use prefix budgets.
    out = np.empty((len(codes), len(ARMS), len(BUDGETS), 5), dtype=np.uint8)
    for a, arm in enumerate(ARMS):
        ll = np.zeros((len(codes), len(LABELS)))
        for t in range(96):
            ll += tables[BLOCKS[arm][t % 24]][codes[:, a*96+t]]
            if t+1 in BUDGETS:
                out[:, a, BUDGETS.index(t+1)] = classify(ll)
    return out


def infer(root):
    with gzip.open(root / "observations.bin.gz", "rb") as f:
        data = np.frombuffer(f.read(), dtype=np.uint8).reshape(-1, 1+2*len(SCHEDULE))
    if np.any(data[:, 0] >= len(GRAPHS)) or np.any(data[:, 1::2] >= 81):
        raise ValueError("bad observation")
    result = np.empty((len(data), 3, 3, 2, 5), dtype=np.uint8)
    for i, graph in enumerate(GRAPHS):
        mask = data[:, 0] == i
        batch = data[mask, 1:].reshape(-1, len(SCHEDULE), 2)
        tables = {scene: log_tables(scene, graph) for scene in ALL}
        for v in (0, 1):
            available = {s: pair[v] for s, pair in tables.items()}
            result[mask, :, :, v] = predict(project(batch, v), available)
        del tables, available
    return result.tobytes()


if __name__ == "__main__":
    root = Path(__file__).parent
    with gzip.GzipFile(str(root / "calls.bin.gz"), "xb", mtime=0) as out:
        out.write(infer(root))

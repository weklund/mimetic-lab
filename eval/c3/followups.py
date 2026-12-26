"""Exploratory D-view comparisons on the published reference observations."""

from collections import Counter
import gzip
import json
from pathlib import Path
import sys

import numpy as np

from .design import BASE, GRAPHS, LABELS, PROBES
from .likelihood import classify, law, probability
from .predict import decode, project
from .score import open_key

ROOT = Path(__file__).parent


def reference():
    _, keys = open_key(ROOT, ROOT / "key.json")
    frozen = (ROOT / "predictions.txt").read_text().splitlines()
    data = {g: [] for g in GRAPHS}
    with gzip.open(ROOT / "observations.txt.gz", "rt") as f:
        for row, key, line in zip(f, keys, frozen, strict=True):
            _, condition, graph, rule, _ = key
            if condition != "reference":
                continue
            name, *groups = row.split()
            if graph != name:
                raise ValueError("wrong graph")
            data[graph].append(([decode(g) for g in groups], rule, line.split()[-1]))

    gain = json.loads((ROOT / "fit.json").read_text())["gain"]
    for graph, batch in data.items():
        raw, truth, predictions = zip(*batch)
        obs = project(np.asarray(raw), "D")
        ll = np.zeros((len(obs), len(LABELS)))
        for j, rule in enumerate(LABELS):
            for i, scene in enumerate(BASE + PROBES):
                part = obs[:, 3*i:3*i+3].reshape(-1, 5)
                p = probability(law(rule, scene, graph, gain), "D", part)
                ll[:, j] += np.log(p).reshape(-1, 3).sum(axis=1)
        if not np.array_equal(classify(ll), predictions):
            raise ValueError("failed to reproduce registered D predictions")
        weights = np.exp(ll - ll.max(axis=1, keepdims=True))
        yield from zip(truth, predictions, weights / weights.sum(axis=1, keepdims=True))


def followups():
    rows = list(reference())
    if len(rows) != 11264:
        raise ValueError("incomplete reference data")
    m, f = LABELS.index("M"), LABELS.index("F")
    thresholds = {}
    for threshold in (.80, .65, .50, 0):
        calls = Counter(t for t, _, p in rows if p[m] >= threshold and
                        p[m] == max(p) and sum(p == p[m]) == 1)
        thresholds[str(threshold)] = dict(calls_by_truth=calls, calls=calls.total(),
                                          recall=calls["M"]/1024, precision=calls["M"]/calls.total())
    ranks = {}
    for rule, target, rival in (("M", m, f), ("F", f, m)):
        subset = [(prediction, p) for t, prediction, p in rows if t == rule]
        leaders = [LABELS[p.argmax()] if sum(p == max(p)) == 1 else "tie" for _, p in subset]
        ranks[rule] = dict(first=Counter(leaders),
                           first_when_unresolved=Counter(x for x, (y, _) in zip(leaders, subset)
                                                         if y == "?"),
                           beats_rival=sum(int(p[target] > p[rival]) for _, p in subset),
                           pair_ties=sum(int(p[target] == p[rival]) for _, p in subset))
    return dict(thresholds=thresholds, ranks=ranks)


if __name__ == "__main__":
    result = json.dumps(followups(), indent=2, sort_keys=True) + "\n"
    if "--check" in sys.argv:
        if result != (ROOT / "followups.json").read_text():
            raise SystemExit("C3 exploratory comparison mismatch")
        print("Verified both C3 follow-ups")
    else:
        print(result, end="")

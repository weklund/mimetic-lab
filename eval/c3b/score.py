"""Verify the key commitment, invert the shuffle and score all assigned cases."""

import csv
import gzip
from hashlib import sha256
import io
from itertools import product
import json
from math import sqrt
from statistics import NormalDist

import numpy as np

from eval.c3.design import GRAPHS
from .design import ARMS, BUDGETS, CUTOFFS, LABELS, VIEWS
from .direct import direct
from .generate import REPS, SETTINGS, TRUTHS, key_bytes, permutation

Z = NormalDist().inv_cdf(1 - .05/26)
ZG = NormalDist().inv_cdf(1 - .05/52)
OUTCOMES = (*LABELS, "?")
FOCAL = ("M", "F", "R", "U")


def open_key(root, key):
    raw = key.read_bytes()
    if sha256(raw).hexdigest() != (root / "commitment.txt").read_text().strip():
        raise ValueError("key differs from commitment")
    seed = json.loads(raw)["master"]
    if key_bytes(seed) != raw:
        raise ValueError("invalid key mapping")
    return seed


def load_calls(root, seed):
    with gzip.open(root / "calls.bin.gz", "rb") as f:
        shuffled = np.frombuffer(f.read(), dtype=np.uint8).reshape(-1, 3, 3, 2, 5)
    order = permutation(seed)
    if len(shuffled) != len(order) or np.any(shuffled >= len(OUTCOMES)):
        raise ValueError("invalid decision stream")
    calls = shuffled[np.argsort(order)].reshape(2, 2, len(TRUTHS), REPS, 3, 3, 2, 5)
    n = calls[:, :, :, :, 0]
    if np.isin(n[..., :4], [LABELS.index(r) for r in ("M", "F", "R")]).any():
        raise ValueError("nonrivalry tie broken")
    if (n[..., -1] != len(LABELS)).any():
        raise ValueError("nonrivalry pair comparison failed")
    if not np.isin(calls[..., -1], [OUTCOMES.index(r) for r in ("M", "F", "?")]).all():
        raise ValueError("invalid pair decision")
    for i in range(3):
        a, b = calls[..., i], calls[..., i+1]
        if ((a != len(LABELS)) & (a != b)).any():
            raise ValueError("inconsistent confidence thresholds")
    return calls


def interval(value, bounds, threshold, upper=False):
    status = "stated"
    if bounds is not None:
        lo, hi = bounds
        if upper:
            status = "reproduced" if hi <= threshold else "refuted" if lo > threshold else "stated"
        else:
            status = "reproduced" if lo >= threshold else "refuted" if hi < threshold else "stated"
    return {"estimate": value, "interval": bounds,
            "maximum" if upper else "minimum": threshold, "status": status}


def wilson(x):
    p = float(x.mean())
    a = ZG**2 / len(x)
    mid = (p+a/2)/(1+a)
    half = ZG * sqrt((p*(1-p)+a/4)/len(x))/(1+a)
    return max(0., mid-half), min(1., mid+half)


def decisions(calls):
    def hits(t, label=None, arm="X", budget=96, view="reports", cutoff=.8):
        column = calls[0, :, TRUTHS.index(t), :, ARMS.index(arm), BUDGETS.index(budget),
                       VIEWS.index(view), CUTOFFS.index(cutoff)]
        return (column == LABELS.index(label or t)).astype(float)

    def level(t, label=None):
        rows = hits(t, label)
        ci = 100*np.mean([wilson(row) for row in rows], axis=0)
        return interval(100*rows.mean(), ci.tolist(), 5 if label else 60, upper=bool(label))

    def difference(truths, first, second, minimum):
        # Average over focal labels and both graphs inside a replicate index.
        blocks = 100*np.mean([hits(r, **first)-hits(r, **second) for r in truths], axis=(0, 1))
        value = blocks.mean()
        width = Z * blocks.std(ddof=1)/sqrt(REPS)
        return interval(value, [value-width, value+width] if width else None, minimum)

    short = dict(budget=24)
    leader = dict(budget=24, cutoff=0.)
    return {
        "L112": {r: level(r) for r in ("R", "U")},
        "L113": {r: level(r) for r in ("M", "F")},
        "L114": {"focal": difference(FOCAL, {}, short, 20)},
        "L115": {"M": difference(["M"], leader, short, 20),
                 "F_as_M": difference(["F"], dict(leader, label="M"), dict(short, label="M"), 5)},
        "L116": {r: difference([r], short, dict(short, arm="C"), 10) for r in ("M", "F", "R")},
        "L117": {r: level("W", r) for r in ("R", "U")},
        "L118": {"focal": difference(FOCAL, short, dict(short, view="votes"), 5)},
    }


def tables(calls):
    full, pair = io.StringIO(), io.StringIO()
    out = csv.writer(full, lineterminator="\n")
    two = csv.writer(pair, lineterminator="\n")
    labels = ["condition", "graph", "arm", "budget", "view"]
    out.writerow([*labels, "cutoff", "truth", *OUTCOMES, "n", "coverage",
                  "recall", "precision", "accuracy_when_called"])
    two.writerow([*labels, "truth", "M", "F", "tie"])
    for (c, name), graph, (a, arm), (b, budget), (v, view) in product(
            enumerate(SETTINGS), (*GRAPHS, "both"), enumerate(ARMS),
            enumerate(BUDGETS), enumerate(VIEWS)):
        base = [name, graph, arm, budget, view]
        data = calls[c, :, :, :, a, b, v, :]
        if graph != "both":
            data = data[[GRAPHS.index(graph)]]
        for r in ("M", "F"):
            values = data[:, TRUTHS.index(r), :, -1]
            two.writerow([*base, r, *(int((values == OUTCOMES.index(x)).sum()) for x in ("M", "F", "?"))])
        for k, cutoff in enumerate(CUTOFFS):
            counts = np.array([np.bincount(data[:, i, :, k].ravel(), minlength=len(OUTCOMES))
                               for i in range(len(TRUTHS))])
            for i, r in enumerate((*TRUTHS, "known")):
                row = counts[i] if r != "known" else counts[:-1].sum(axis=0)
                hits = row[i] if r != "known" else counts[:-1, :-1].trace()
                n = row.sum()
                labeled = n-row[-1]
                positive = counts[:, i].sum() if i < len(LABELS) else 0
                if r == "known":
                    positive = counts[:, :-1].sum()  # All calls, including mistakes on W.
                out.writerow([*base, cutoff, r, *row, n, labeled/n,
                              hits/n if r != "W" else "", hits/positive if positive else "",
                              hits/labeled if labeled and r != "W" else ""])
    return {"confusion.csv": full.getvalue(), "pairwise.csv": pair.getvalue()}


def score(root, seed):
    calls = load_calls(root, seed)
    evidence, components = direct()
    components.update(decisions(calls))
    results = {}
    for key, group in components.items():
        states = {part["status"] for part in group.values()}
        status = ("refuted" if "refuted" in states else
                  "reproduced" if states == {"reproduced"} else "stated")
        results[key] = dict(status=status, components=group)
    return {**tables(calls), "results.json": json.dumps(results, indent=2, allow_nan=False)+"\n",
            "direct.json": json.dumps(evidence, indent=2, allow_nan=False)+"\n"}

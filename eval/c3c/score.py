"""After the freeze, validate labels and score the complete registered grid."""

import csv
from hashlib import sha256
import gzip
import io
from itertools import product
import json
from math import sqrt
from statistics import NormalDist

import numpy as np

from .design import ARMS, BUDGETS, CAL, LABELS, REJECTED, UNKNOWN, VIEWS
from .direct import direct
from .generate import REPS, SETTINGS, STREAMS, TRUE, encoded, order

Z = NormalDist().inv_cdf(1-.05/36)
OUTCOMES = (*LABELS, "unresolved", "rejected")


def open_key(root, key):
    raw = key.read_bytes()
    if sha256(raw).hexdigest() != (root / "commitment.txt").read_text().strip():
        raise ValueError("commitment mismatch")
    seed = json.loads(raw)["master"]
    if encoded(seed) != raw:
        raise ValueError("bad key mapping")
    return seed


def screen(data):
    label, ranks = data[..., 0], data[..., 1:]
    if (np.any(label > UNKNOWN) or ranks.shape[-1] != len(LABELS)
            or np.any(ranks < 1) or np.any(ranks > CAL+1)):
        raise ValueError("bad rank or label")
    return np.where(ranks.max(axis=-1)/(CAL+1) <= .05, REJECTED, label)


def calls(root, seed):
    with gzip.open(root / "calls.bin.gz", "rb") as f:
        data = np.frombuffer(f.read(), dtype="<u2").reshape(len(STREAMS)*REPS, 2, 3, 2, 6)
    rows = data[np.argsort(order(seed))].reshape(len(SETTINGS), len(TRUE), REPS, 2, 3, 2, 6)
    return rows[..., 0], screen(rows)


def verdict(x, bounds, limit, upper=False):
    status = "stated"
    if bounds is not None:
        lo, hi = bounds
        if upper:
            status = "reproduced" if hi <= limit else "refuted" if lo > limit else "stated"
        else:
            status = "reproduced" if lo >= limit else "refuted" if hi < limit else "stated"
    return {"estimate": x, "interval": bounds, "maximum" if upper else "minimum": limit,
            "status": status}


def rate(flags, limit, upper=False):
    p = float(flags.mean())
    z2 = Z**2 / len(flags)
    center = (p + z2/2)/(1+z2)
    width = Z*sqrt((p*(1-p)+z2/4)/len(flags))/(1+z2)
    return verdict(100*p, [100*max(0., center-width), 100*min(1., center+width)],
                   limit, upper)


def recovery(labels):
    def mean(condition=0, arm=0, budget=2, view=1):
        observed = labels[condition, :len(LABELS), :, arm, budget, view]
        return (observed == np.arange(len(LABELS))[:, None]).mean(axis=0)

    def difference(x, y, limit):
        changes = 100*(x-y)
        width = Z*changes.std(ddof=1)/sqrt(len(changes))
        m = changes.mean()
        return verdict(m, [m-width, m+width] if width else None, limit)

    primary = labels[0, :, :, 0, 2, 1]
    full, short = mean(), mean(budget=0)
    return {
        "L122": {r: rate(primary[i] == i, 60) for i, r in enumerate(LABELS)},
        "L123": {"budget": difference(full, short, 15)},
        "L124": {"reports": difference(short, mean(budget=0, view=0), 5)},
        "L125": {"fixed": difference(short, mean(arm=1, budget=0), 5)},
        "L126": {r: rate(primary[i] == REJECTED, 10, True) for i, r in enumerate(LABELS)},
        "L127": {r: rate(primary[TRUE.index(r)] == REJECTED, 60) for r in TRUE[len(LABELS):]},
        "L128": {r: rate(primary[TRUE.index(r)] < UNKNOWN, 5, True) for r in TRUE[len(LABELS):]},
        "L129": {"both": difference(mean(condition=3), full, -10)},
    }


def confusion(closed, screened):
    stream = io.StringIO()
    w = csv.writer(stream, lineterminator="\n")
    w.writerow(["condition", "arm", "groups", "view", "screen", "truth", *OUTCOMES,
                "n", "coverage", "recall", "precision", "rejection_rate"])
    for (i, setting), (j, arm), (b, budget), (v, view), (mode, grid) in product(
            enumerate(SETTINGS), enumerate(ARMS), enumerate(BUDGETS), enumerate(VIEWS),
            [("off", closed), ("on", screened)]):
        block = grid[i, :, :, j, b, v]
        counts = np.array([np.bincount(x, minlength=len(OUTCOMES)) for x in block])
        for k, r in enumerate(TRUE):
            row = counts[k]
            n = int(row.sum())
            known = k < len(LABELS)
            assigned = counts[:, k].sum() if known else 0
            w.writerow([setting, arm, budget, view, mode, r, *row, n,
                        row[:UNKNOWN].sum()/n, row[k]/n if known else "",
                        row[k]/assigned if assigned else "", row[REJECTED]/n])
    return stream.getvalue()


def score(root, seed):
    closed, screened = calls(root, seed)
    archive, components = direct()
    components.update(recovery(screened))
    results = {}
    for key, group in components.items():
        states = {part["status"] for part in group.values()}
        status = ("refuted" if "refuted" in states else
                  "reproduced" if states == {"reproduced"} else "stated")
        results[key] = dict(status=status, components=group)
    return {"confusion.csv": confusion(closed, screened),
            "direct.json": json.dumps(archive, indent=2, allow_nan=False)+"\n",
            "results.json": json.dumps(results, indent=2, allow_nan=False)+"\n"}

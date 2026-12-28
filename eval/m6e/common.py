"""Shared draw and archive conventions."""

import csv
from io import StringIO
from math import sqrt

import numpy as np

SEED = 106650
TRIALS = 4096
BATCH = 32
BUDGETS = (400, 1600, 6400)
HOLDOUT = (800, 3200, 12800)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def stream(stage, i, j):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([SEED, stage, i, j])))


def csv_bytes(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{x:.10f}" if isinstance(x, float) else x for k, x in row.items()})
    return out.getvalue().encode()


def summary(row):
    data = {k: v for k, v in row.items() if k not in ("events", "seed", "totals", "digest")}
    for key, value in row["events"].items():
        p = value/TRIALS
        data[key] = p
        data[key+"_mcse"] = sqrt(p*(1-p)/TRIALS)
    return data

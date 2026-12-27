"""C3g independent recount. Never import the C3g generator or scorer."""

import csv
import gzip
import hashlib
import json
from math import log, sqrt
from pathlib import Path

import numpy as np

from eval.c3e.audit import response, unpack
from eval.c3f.audit import recount, survival

HERE = Path(__file__).parent
N = 16384
RULES = "UWRVT"
NAMES = ("primary", "split")
# Transcribed from the registration, independent of the factorial constructor.
DATES = {
    "PEE": (1, 5, 6, 9), "PEL": (1, 7, 8, 11),
    "PLE": (3, 5, 6, 9), "PLL": (3, 7, 8, 11),
    "CEE": (1, 5, 6, 7), "CEL": (1, 7, 8, 9),
    "CLE": (3, 5, 6, 7), "CLL": (3, 7, 8, 9),
    "MEE": (1, 6, 7, 9), "MEL": (1, 7, 8, 10),
    "MLE": (4, 6, 7, 9), "MLL": (4, 7, 8, 10),
}


def require(ok, key):
    if not ok:
        raise ValueError(f"C3g recount failed at {key}")


def schedules(folder):
    with (folder/"panels.csv").open() as file:
        reader = csv.reader(file)
        require(next(reader) == "panel update first repeat1 repeat2 repeat3 lag_sum shared".split(),
                "panel header")
        for panel, offsets in DATES.items():
            receipts = {d: [] for d in range(1, 230)}
            last = None
            for t in range(1, 241):
                name, update, *rest = next(reader)
                days = list(map(int, rest[:4]))
                require(name == panel and int(update) == t, (panel, t))
                require(tuple(t-d for d in days) == offsets, (panel, "lags"))
                require(int(rest[4]) == 4*t-sum(days), (panel, "age sum"))
                overlap = len(set(days) & last) if last else None
                require(rest[5:] == ["" if last is None else str(overlap)], "overlap")
                if last:
                    require(overlap == (2 if panel[0] == "C" else 1), "shared posts")
                last = set(days)
                for day in days:
                    if day in receipts:
                        receipts[day].append(t % 12)
            for day, people in receipts.items():
                require(len(people) == len(set(people)) == 4 and day % 12 not in people,
                        (panel, day, people))
        require(next(reader, None) is None, "extra panels")


def generator(j, k):
    return np.random.default_rng([82166, j, k])


def transitions(rule, offsets, start, votes, signals, draws):
    """Check every archived ballot against scalar cutoffs for 18 input states."""
    # With a=2^(y/2), the three probabilities are (a²,1,2a)/(a+1)².
    thresholds = []
    for x in (-1, 1):
        for raw in range(-4, 5):
            a = 2**((x + response(rule, raw*7/4))/2)
            thresholds.append((a*a/(1+a)**2, (a*a+1)/(1+a)**2))
    alex, both = np.array(thresholds).T
    history = np.hstack((start, votes))
    indices = np.where(signals > 0, 13, 4).astype(np.int8)
    for lag in offsets:
        indices += history[:, 12-lag:252-lag]
    expected = np.where(draws < alex[indices], 1, np.where(draws < both[indices], -1, 0))
    require(np.array_equal(votes, expected), (rule, offsets, "transition"))


def audit_score(result):
    """Recompute the contrasts from total event counts and score by claim ID."""
    tables = {}
    unit = sqrt(2*log(6000)/N)
    for opening in NAMES:
        for g in "PCM":
            for rule in RULES:
                a, b, c, d = [result["cells"][f"{opening}/{g}{arm}/{rule}"]["hit"]
                              for arm in ("EE", "EL", "LE", "LL")]
                effects = dict(A=(a+b-c-d)/2, B=(a+c-b-d)/2, D=c-b, J=a-d, I=a+d-b-c)
                for metric, count in effects.items():
                    mean = count/N
                    radius = unit*(2 if metric == "I" else 1)
                    tables[f"{opening}/{g}/{rule}/{metric}"] = dict(
                        estimate=mean, lower=mean-radius, upper=mean+radius)
    require(result["intervals"] == tables, "150 intervals")
    claims = {}
    for number in range(166, 191):
        opening = "split" if 181 <= number <= 185 else "primary"
        grid = "M" if number >= 186 else "P"
        metric = "A" if number <= 170 else "B" if number <= 175 else "D"
        rule = RULES[(number-166) % 5]
        key = f"{opening}/{grid}/{rule}/{metric}"
        lo, hi = tables[key]["lower"], tables[key]["upper"]
        band = number in (176,177,180,181,182,185,186,187,188,189,190)
        left, right = (-.05, .05) if band else (.05, float("inf"))
        status = "stated"
        if left <= lo <= hi <= right:
            status = "reproduced"
        if hi < left or lo > right:
            status = "refuted"
        claims[f"L{number}"] = dict(key=key, criterion="equivalence" if band else "minimum",
                                    mark=.05, status=status)
    require(result["claims"] == claims, "25 decisions")


def audit(folder=HERE):
    result = json.loads((folder/"results.json").read_text())
    require(result["groups_per_cell"] == N and result["updates"] == 240, "dimensions")
    require(result["conditional_survival"] == survival(), "survival")
    schedules(folder)
    cells, hashes = {}, {}
    with (folder/"trajectories.csv").open() as file:
        reader = csv.reader(file)
        require(next(reader) == "opening panel rule update unanimous ever".split(), "columns")
        for j, name in enumerate(NAMES):
            digest = hashlib.sha256()
            private = generator(j, 0).uniform(size=(N, 241))
            h = np.where(private[:, 0] < .5, 1, -1)
            signals = np.where(private[:, 1:] < 2/3, h[:, None], -h[:, None])
            start = np.zeros((N, 12), dtype=np.int8)
            start[:, 11] = 1
            if j == 1:
                keys = generator(j, 1).uniform(size=(N, 12))
                start = np.array([1]*5 + [-1]*5 + [0, 0], dtype=np.int8)[np.argsort(keys, kind="stable")]
            with gzip.open(folder/f"{name}.bin.gz") as data:
                raw = data.read(N*12)
                digest.update(raw)
                require(raw == start.tobytes(), "opening")
                for panel in ["O", *DATES]:
                    for rule in ("O" if panel == "O" else RULES):
                        key = f"{name}/{panel}/{rule}"
                        raw = data.read(N*48)
                        digest.update(raw)
                        votes = unpack(raw, N)
                        u = generator(j, 2+"OUWRVT".index(rule)).uniform(size=(N, 240))
                        transitions(rule, DATES.get(panel, ()), start, votes, signals, u)
                        cells[key], curve = recount(start, votes, h)
                        for row in curve:
                            require(next(reader) == key.split("/") + list(map(str, row)), (key, row[0]))
                require(not data.read(1), "extra ballots")
            hashes[name] = digest.hexdigest()
            print("Recounted", name, flush=True)
        require(next(reader, None) is None, "extra trajectory rows")
    require(result["sha256"] == hashes, "digests")
    require(result["cells"] == cells, "cell totals")
    audit_score(result)
    print("Verified 1,998,848 paths, 479,723,520 ballots, 29,280 trajectory rows, 150 intervals and 25 decisions")


if __name__ == "__main__":
    audit()

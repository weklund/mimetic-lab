"""Decode schedules independently, simulate by voter ID and check all 390 contrasts."""

import argparse
import csv
import gzip
import hashlib
import json
from math import sqrt, log
from pathlib import Path

import numpy as np

from eval.c3i.audit import graph
from eval.c3j.audit import limits

ROOT = Path(__file__).parent
N = 2**16
RULES = "UWRVT"
ARMS = "K AZ BZ AR BR LAZ LBZ LAR LBR PAZ PBZ PAR PBR SZ SR IZ IR".split()
ROUTES = ["0000", "1100", "0011"]
FIELDS = ["E", "P", "L", "O", "M", "S", "during"]


def check(ok, label):
    if not ok:
        raise ValueError(f"C3m audit failed at {label}")


def noise(rule, n):
    def uniform(k, width):
        return np.random.default_rng([88362, k]).uniform(size=(n, width))
    match = uniform(0, 240) < 2/3
    match[:, 1::2] = ~match[:, 1::2]
    idx = (4+9*match.T).astype("i1", order="C")
    u = uniform(1+RULES.index(rule), 240).T.copy()
    dates = np.where(uniform(6, 4) < .5, [6, 18, 6, 18], [12, 24, 12, 24]).astype("u1")
    return idx, u, dates


def calendar(arm, dates):
    # The sentinel 2 means to use the freely generated ballot.
    plan = np.full((6, 2, len(dates)), 2, dtype="i1")
    plan[0] = 1
    for j, name in enumerate("AB"):
        if arm == "K" or (name not in arm and arm[0] not in ("S", "I")):
            continue
        v = -int(arm.endswith("R"))
        if arm.startswith("L"):
            plan[5, j] = v
        elif len(arm) == 2 and arm[0] == name:
            plan[0, j] = v
        else:
            plan[0, j] = plan[5, j] = v
            who = j if arm[0] != "S" else 0
            for times in dates[:, 2*who:2*who+2].T:
                plan[times//6, j, np.arange(len(dates))] = v
    return plan


def rebuild(net, arm, idx, u, dates, cut):
    plan = calendar(arm, dates)
    n = len(dates)
    roster = np.ones((12, n), dtype="i1")
    roster[10:] = plan[0]
    tape = np.empty((242, n), dtype="i1")
    tape[:2] = plan[0]
    record = np.zeros((7, n), dtype="u1")
    curves = []
    for t in range(1, 121):
        i = 2*t
        left = (i-2) % 12
        for g in (0, 1):
            key = idx[i-2+g].copy()
            for voter in net.predecessors(left+g):
                key += roster[voter]
            uniform = u[i-2+g]
            tape[i+g] = np.where(uniform < cut[0, key], 1,
                                 np.where(uniform < cut[1, key], -1, 0))
            if left == 10 and t <= 30:
                prescribed = plan[t//6, g]
                np.copyto(tape[i+g], prescribed, where=prescribed != 2)
        roster[left:left+2] = tape[i:i+2]
        current = roster.sum(axis=0, dtype="i1")
        plus, minus, split = current == 12, current == -12, abs(current) != 12
        new = (tape[i] < 0).astype("u1") + (tape[i+1] < 0)
        if 6 <= t <= 17:
            record[0] += split
        if 36 <= t <= 47:
            record[1] += split
        if 109 <= t <= 120:
            record[2] += split
        if 36 <= t <= 95:
            record[3] |= plus
            record[4] |= minus
            record[5] += new
        if 6 <= t <= 29:
            record[6] += split
        curves.append([t, int(plus.sum()), int(minus.sum()), int(new.sum())])
    return tape.T.copy(), record.T.copy(), curves


def compare_paths(arm, path, saved, dates):
    if arm == "K" or arm in ("AZ", "AR", "BZ", "BR", "SZ", "SR"):
        saved[arm] = path
    elif arm.startswith("L"):
        check(np.array_equal(saved["K"][:, :60], path[:, :60]), "late prefix")
    elif arm.startswith("P"):
        first = dates[:, 0 if arm[1] == "A" else 2]
        for t in (6, 12):
            mask = first == t
            check(np.array_equal(saved[arm[1:]][mask, :2*t], path[mask, :2*t]), "solo prefix")
    else:
        same = (dates[:, 0] == dates[:, 2]) & (dates[:, 1] == dates[:, 3])
        check(np.array_equal(saved["S"+arm[1]][same], path[same]), "accidental synchrony")


def recount(doc, rule, records, n):
    effects, expected = [], {}
    radius = sqrt(2*log(15600)/n)
    def group(start, metric, column, pairs, scale=12, mode="min"):
        margins = []
        for route in ROUTES:
            for a, b in pairs:
                v = records[route, a][:, column].astype(int)-records[route, b][:, column]
                estimate = int(v.sum())/(n*scale)
                effects.append(dict(metric=metric, field=FIELDS[column], route=route,
                                    treatment=a, control=b, estimate=estimate,
                                    lower=estimate-radius, upper=estimate+radius))
                if route == "0000":
                    continue
                if mode == "min":
                    margins.append(estimate-.05)
                elif mode == "cap":
                    margins.append(.05-estimate)
                else:
                    margins.append(.05-abs(estimate))
        m = min(margins)
        expected["L"+str(start+RULES.index(rule))] = (
            "reproduced" if m >= radius else "refuted" if m < -radius else "stated")

    group(362, "Impact", 0, [("AR", "AZ"), ("BR", "BZ")])
    group(367, "Fade", 2, [("AR", "AZ"), ("BR", "BZ")], mode="eq")
    group(372, "RepeatZ", 1, [("PAZ", "AZ"), ("PAZ", "LAZ"), ("PBZ", "BZ"), ("PBZ", "LBZ")])
    group(377, "RepeatR", 1, [("PAR", "AR"), ("PAR", "LAR"), ("PBR", "BR"), ("PBR", "LBR")])
    group(382, "Tail", 2, [("PAZ", "LAZ"), ("PBZ", "LBZ"), ("PAR", "LAR"), ("PBR", "LBR")], mode="eq")
    group(387, "TogetherZ", 1, [("SZ", "IZ")])
    group(392, "TogetherR", 1, [("SR", "IR")])
    group(397, "Withdraw", 3, [("K", "SZ"), ("K", "IZ")], 1)
    group(402, "Switch", 4, [("SZ", "K"), ("IZ", "K")], 1, "cap")
    group(407, "Support", 5, [("SZ", "K"), ("IZ", "K")], 120, "cap")
    group(412, "Redirect", 4, [("SR", "SZ"), ("IR", "IZ")], 1)
    key = lambda r: (r["route"], r["metric"], r["treatment"], r["control"])
    check(sorted(effects, key=key) == sorted(doc["effects"], key=key), "paired intervals")
    check(expected == doc["claims"], "claim decisions")


def audit(rule, folder=ROOT, n=N):
    doc = json.loads((folder/f"{rule}.json").read_text())
    check((doc["rule"], doc["worlds"], doc["ticks"]) == (rule, n, 120), "metadata")
    idx, u, dates = noise(rule, n)
    overlap = (dates[:, 0] == dates[:, 2]).astype(int)+(dates[:, 1] == dates[:, 3])
    check(doc["coincidences"] == [int((overlap == k).sum()) for k in range(3)], "timing")
    cut = limits(rule)
    buf = gzip.decompress((folder/f"{rule}.bin.gz").read_bytes())
    pos = 4*n
    check(buf[:pos] == dates.tobytes(), "dates")
    with (folder/f"{rule}.csv").open() as f:
        curve = iter(list(csv.reader(f)))
    check(next(curve) == "route arm tick original alternative new_alternative_votes".split(), "header")
    records, cells = {}, {}
    for route in ROUTES:
        net = graph(int(route, 2))
        saved, cells[route] = {}, {}
        for arm in ARMS:
            path, record, series = rebuild(net, arm, idx, u, dates, cut)
            compare_paths(arm, path, saved, dates)
            check(record.tobytes() == buf[pos:pos+7*n], (route, arm, "records"))
            pos += 7*n
            for row in series:
                check(next(curve) == [route, arm, *map(str, row)], (route, arm, row[0]))
            totals = {k: int(v.sum()) for k, v in zip(FIELDS, record.T, strict=True)}
            totals["sha256"] = hashlib.sha256(path.tobytes()).hexdigest()
            cells[route][arm] = totals
            records[route, arm] = record
    check(next(curve, None) is None and pos == len(buf), "extra records")
    check(cells == doc["cells"], "totals and ballot hashes")
    recount(doc, rule, records, n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    rule = parser.parse_args().rule
    audit(rule)
    print(rule, "verified all schedules, ballots, outcomes, 78 differences and 11 decisions")

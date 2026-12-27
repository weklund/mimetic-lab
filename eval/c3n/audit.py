"""Independent C3n reconstruction by voter ID, scalar cutoffs and first-hit labels."""

import argparse
import csv
import gzip
import hashlib
import json
from math import isclose, log, sqrt
from pathlib import Path

import numpy as np

from eval.c3i.audit import graph
from eval.c3j.audit import limits

ROOT = Path(__file__).parent
RULES, ROUTES = "UWRVT", ("0000", "1100", "0011")
ARMS = ("PAR", "LAR", "PBR", "LBR")
COLUMNS = "EA EO ED LA LO LD XA XO XD AA OO".split()


def check(ok, label):
    if not ok:
        raise ValueError(f"C3n audit failed at {label}")


def noise(rule, block, size):
    def draws(s, width):
        return np.random.default_rng([89417, block, s]).uniform(size=(size, width))
    correct = draws(0, 480) < 2/3
    correct[:, 1::2] = ~correct[:, 1::2]
    idx = (4+9*correct.T).astype("i1", order="C")
    u = draws(RULES.index(rule)+1, 480).T.copy()
    dates = np.where(draws(6, 4) < .5, [6, 18, 6, 18], [12, 24, 12, 24]).astype("u1")
    return idx, u, dates


def rebuild(net, arm, idx, u, dates, cut):
    n = len(dates)
    g = int(arm[1] == "B")
    repeated = arm[0] == "P"
    schedule = dates[:, 2*g:2*g+2]
    roster = np.ones((12, n), dtype="i1")
    if repeated:
        roster[10+g] = -1
    path = np.empty((482, n), dtype="i1")
    path[:2] = roster[10:]
    record = np.zeros((11, n), dtype="u1")
    record[9:] = 2
    counts = np.empty((240, 3), dtype="i8")
    for t in range(1, 241):
        left = (2*t-2) % 12
        for j in (0, 1):
            key = idx[2*t-2+j].copy()
            for voter in net.predecessors(left+j):
                key += roster[voter]
            z = u[2*t-2+j]
            choice = np.where(z < cut[0, key], 1, np.where(z < cut[1, key], -1, 0))
            if left+j == 10+g and t <= 30:
                if t == 30:
                    choice[:] = -1
                elif repeated:
                    choice[(schedule == t).any(axis=1)] = -1
            path[2*t+j] = choice
        roster[left:left+2] = path[2*t:2*t+2]
        total = roster.sum(axis=0, dtype="i1")
        a, o = total == -12, total == 12
        counts[t-1] = a.sum(), o.sum(), n-a.sum()-o.sum()
        for w, (lo, hi) in enumerate(((36, 47), (109, 120), (229, 240))):
            if lo <= t <= hi:
                record[3*w] += a
                record[3*w+1] += o
                record[3*w+2] += abs(total) != 12
                if w < 2:
                    label = record[9+w]
                    label[(label == 2) & a] = 0
                    label[(label == 2) & o] = 1
    return path.T.copy(), record.T.copy(), counts


def recount(doc, rule, rows):
    effects = {(x["route"], x["voter"], x["field"]): x for x in doc["effects"]}
    check(len(effects) == len(doc["effects"]) == 66, "contrast count")
    margins = [[] for _ in range(13)]
    for i, route in enumerate(ROUTES):
        for g, name in enumerate("AB"):
            p, l = rows[i, 2*g:2*g+2].astype(int)
            for k, field in enumerate(COLUMNS):
                if k < 9:
                    d = p[:, k]-l[:, k]
                    scale = 12
                else:
                    d = ((p[:, 9:] == k-9).all(axis=1).astype(int)
                         -(l[:, 9:] == k-9).all(axis=1).astype(int))
                    scale = 1
                a, b = "P"+name+"R", "L"+name+"R"
                if k in (1, 4, 7, 10):
                    d, a, b = -d, b, a
                e = effects[route, name, field]
                check((a, b, int(d.sum()), int((d*d).sum())) ==
                      (e["treatment"], e["control"], e["total"], e["squares"]), "sign or totals")
                x = d/scale
                mean, var = float(x.mean()), float(x.var(ddof=1))
                h = log(26400)
                rad = sqrt(2*var*h/len(x)) + 14*h/(3*(len(x)-1))
                for key, expected in zip(("estimate", "variance", "lower", "upper"),
                                         (mean, var, mean-rad, mean+rad), strict=True):
                    check(isclose(e[key], expected, abs_tol=1e-13, rel_tol=0), key)
                if i:
                    if k < 9:
                        gap = .01-abs(mean) if k % 3 == 2 else mean-.01
                        margins[k].append((gap, rad))
                        if k in (6, 7):
                            margins[k+3].append((.01-abs(mean), rad))
                    else:
                        margins[k+2].append((mean, rad))
    result = {}
    for j, group in enumerate(margins):
        check(len(group) == 4, "component coverage")
        accept = all(x > r if j >= 11 else x >= r for x, r in group)
        reject = any(x <= -r if j >= 11 else x < -r for x, r in group)
        result["L"+str(417+5*j+RULES.index(rule))] = (
            "reproduced" if accept else "refuted" if reject else "stated")
    check(result == doc["claims"], "verdicts")


def audit(rule, folder=ROOT, blocks=16, size=16384):
    doc = json.loads((folder/f"{rule}.json").read_text())
    n = blocks*size
    check((doc["rule"], doc["worlds"], doc["ticks"]) == (rule, n, 240), "metadata")
    raw = np.frombuffer(gzip.decompress((folder/f"{rule}.bin.gz").read_bytes()), "u1")
    dates = raw[:4*n].reshape(n, 4)
    rows = raw[4*n:].reshape(3, 4, n, 11)
    counts = np.zeros((3, 4, 240, 3), dtype="i8")
    hashes = {(r, a): hashlib.sha256() for r in ROUTES for a in ARMS}
    nets, cut = [graph(int(route, 2)) for route in ROUTES], limits(rule)
    for b in range(blocks):
        sl = slice(b*size, (b+1)*size)
        inputs = noise(rule, b, size)
        check(np.array_equal(inputs[2], dates[sl]), "calendar")
        for i, route in enumerate(ROUTES):
            for j, arm in enumerate(ARMS):
                path, rec, curve = rebuild(nets[i], arm, *inputs, cut)
                check(np.array_equal(rec, rows[i, j, sl]), (route, arm, "counts or first hits"))
                hashes[route, arm].update(path.tobytes())
                counts[i, j] += curve
                slot = 2*30+j//2
                check((path[:, slot] == -1).all(), "last override")
                if arm == "LAR":
                    late = path
                if arm == "LBR":
                    check(np.array_equal(path[:, :60], late[:, :60]), "pre-intervention prefix")
    with (folder/f"{rule}.csv").open() as file:
        lines = iter(list(csv.reader(file)))
    check(next(lines) == "route arm tick alternative original divided".split(), "header")
    cells = {}
    for i, route in enumerate(ROUTES):
        cells[route] = {}
        for j, arm in enumerate(ARMS):
            sample = rows[i, j]
            joint = [[int(((sample[:, 9] == e) & (sample[:, 10] == l)).sum())
                      for l in range(3)] for e in range(3)]
            totals = dict(zip(COLUMNS[:9], map(int, sample[:, :9].sum(axis=0)), strict=True))
            for w in "ELX":
                check(sum(totals[w+s] for s in "AOD") == n*12, "partition")
            cells[route][arm] = dict(counts=totals, joint=joint, sha256=hashes[route, arm].hexdigest())
            for t, curve in enumerate(counts[i, j], 1):
                check(next(lines) == [route, arm, str(t), *map(str, curve)], "tick curve")
    check(next(lines, None) is None and cells == doc["cells"], "curves, joint tables or hashes")
    recount(doc, rule, rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    rule = parser.parse_args().rule
    audit(rule)
    print(rule, "verified every ballot, first label, joint table, 66 intervals and 13 decisions")

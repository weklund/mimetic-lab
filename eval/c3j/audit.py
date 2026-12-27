"""Independent C3j reconstruction from voter graphs, scalar cutoffs and roster events.

Uses the C3i audit, never the simulation, driver or decision functions.
"""

import argparse
import csv
import gzip
import json
from math import isclose, log, sqrt
from pathlib import Path

import numpy as np

from eval.c3e.audit import response
from eval.c3i.audit import graphs, rebuild

ROOT = Path(__file__).parent
RULES = "UWRVT"
OPENINGS = ["primary", "split", "opposed"]
ENVS = ["shared", "independent", "opposing"]
ROUTES = ["O"]+[format(i, "04b") for i in range(16)]
N = 32768


def check(ok, label):
    if not ok:
        raise ValueError(f"C3j independent check failed at {label}")


def private(j, n=N):
    noise = np.random.default_rng([85246, j, 0]).uniform(size=(n, 242))
    a = 1-2*(noise[:, 0] >= .5).astype("i1")
    b = 1-2*(noise[:, 1] >= .5).astype("i1")
    roster = np.zeros((n, 12), dtype="i1")
    if j == 0:
        roster[:, -1] = 1
    elif j == 1:
        keys = np.random.default_rng([85246, j, 1]).uniform(size=(n, 12))
        rank = np.argsort(keys, kind="stable")
        roster[rank < 5] = 1
        roster[(rank >= 5) & (rank < 10)] = -1
    else:
        roster[:, ::2] = 1
        roster[:, 1::2] = -1
    indices = {}
    for env, right in zip(ENVS, (a, b, -a), strict=True):
        # Offsets into 18 cutoffs, nine leads for either signal sign.
        index = np.empty((240, n), dtype="i1")
        for g, direction in enumerate((a, right)):
            positive = (noise[:, g+2::2] < 2/3) == (direction[:, None] > 0)
            index[g::2] = 4+9*positive.T
        indices[env] = (right, index)
    return roster, a, b, indices


def limits(rule):
    values = []
    for x in (-1, 1):
        for q in range(-4, 5):
            w = 2**((x+response(rule, 7*q/4))/2)
            values.append((w*w/(1+w)**2, (1+w*w)/(1+w)**2))
    return np.array(values).T


def decode(net, roster, a, right, idx, cutoffs, u):
    data, counts, curve, _ = rebuild(net, roster, a, idx, cutoffs, u)
    record = np.frombuffer(data, "u1").reshape(len(a), 6).copy()
    hit = record[:, 0] < 121
    flags = record[:, 5]
    with_a = (flags & 4) != 0
    with_b = hit & (with_a == (a == right))
    flags[with_b] += 64
    counts["aligned_b"] = int(with_b.sum())
    counts["aligned_a"] = counts.pop("aligned")
    return record, counts, curve


def contrasts(matrix):
    # Paired values are formed explicitly before averaging over worlds.
    out, local, contact = {}, {}, {}
    for name, data in matrix.items():
        def avg(routes, kind=0):
            return np.mean([data[r][kind] for r in routes.split()], axis=0)
        m = "1100 0011"
        contact[name] = avg(m)
        local[name] = avg("0000")
        key = name+"."
        out[key+"One"] = avg("1000 0100 0010 0001")-local[name]
        out[key+"Matched"] = contact[name]-local[name]
        out[key+"Pressure"] = contact[name]-avg("O")
        out[key+"Sustained"] = avg(m, 2)-avg("0000", 2)
        out[key+"Terminal"] = avg(m, 3)-avg("0000", 3)
        out[key+"Opposition"] = avg("0000", 1)-avg(m, 1)
        out[key+"Mixing"] = avg("1001")-local[name]
        out[key+"Reach"] = avg("0110 0101 1010")-avg("1001")
    out["LocalLoss"] = local["shared"]-local["opposing"]
    out["MatchedLoss"] = contact["shared"]-contact["opposing"]
    out["Interaction"] = out["opposing.Matched"]-out["shared.Matched"]
    return {k: float(vals.mean()) for k, vals in out.items()}


def verify_scores(rule, report, means):
    check(set(report["effects"]) == set(OPENINGS), "openings")
    bounds = {}
    for o in OPENINGS:
        stored = report["effects"][o]
        check(len(means[o]) == 27 and means[o].keys() == stored.keys(), "contrast names")
        for k, x in means[o].items():
            width = 4 if k == "Interaction" else 2
            half = width*sqrt(log(16200)/(2*N))
            bounds[o, k] = (x-half, x+half)
            for label, number in zip(("estimate", "lower", "upper"), (x, x-half, x+half)):
                check(isclose(number, stored[k][label], abs_tol=1e-12, rel_tol=0), (o, k, label))
    decisions = {}
    metrics = ("shared.Matched independent.Matched opposing.Matched opposing.Pressure "
               "opposing.Sustained opposing.Opposition opposing.Mixing opposing.Reach "
               "MatchedLoss Interaction").split()
    for number, metric in zip(range(246, 296, 5), metrics, strict=True):
        lo, hi = zip(bounds["primary", metric], bounds["split", metric])
        if number == 286:
            yes = min(lo) >= -.05 and max(hi) <= .05
            no = max(lo) > .05 or min(hi) < -.05
        else:
            yes, no = min(lo) >= .05, min(hi) < .05
        status = "reproduced" if yes else "refuted" if no else "stated"
        decisions[f"L{number+RULES.index(rule)}"] = dict(metric=metric, status=status)
    check(decisions == report["claims"], "claim decisions")


def audit(rule, folder=ROOT):
    nets = graphs(ROOT.parent/"c3i")
    report = json.loads((folder/f"{rule}.json").read_text())
    check((report["rule"], report["worlds"], report["ticks"]) == (rule, N, 120), "header")
    totals, means, strata = {}, {}, {}
    with gzip.open(folder/f"{rule}.bin.gz") as f, (folder/f"{rule}.csv").open() as table:
        rows = csv.reader(table)
        check(next(rows) == "opening environment route tick unanimous ever_hit opposing ever_opposed".split(),
              "curve header")
        for j, o in enumerate(OPENINGS):
            start, a, b, signals = private(j)
            check(f.read(N*14) == start.tobytes()+a.tobytes()+b.tobytes(), (o, "inputs"))
            strata[o] = dict(same=int((a == b).sum()), different=int((a != b).sum()))
            u = np.random.default_rng([85246, j, RULES.index(rule)+2]).uniform(size=(N, 240)).T.copy()
            totals[o] = {e: {} for e in ENVS}
            matrix = {e: {} for e in ENVS}
            for route in ROUTES:
                records = {}
                cutoffs = limits("O" if route == "O" else rule)
                for env, (right, idx) in signals.items():
                    rec, cell, curve = decode(nets.get(route), start, a, right, idx, cutoffs, u)
                    records[env] = rec
                    check(f.read(6*N) == rec.tobytes(), (o, route, env, "record"))
                    check(report["cells"][o][env][route] == cell, (o, route, env, "counts or hash"))
                    totals[o][env][route] = cell
                    matrix[env][route] = (rec[:, 0] <= 120, rec[:, 1] <= 120,
                                          (rec[:, 5] & 8) != 0, (rec[:, 5] & 16) != 0)
                    for line in curve:
                        check(next(rows) == [o, env, route, *map(str, line)], (o, env, route, line[0]))
                for label, mask in (("shared", a == b), ("opposing", a != b)):
                    check(np.array_equal(records[label][mask], records["independent"][mask]), "mixture")
            means[o] = contrasts(matrix)
        check(not f.read(1) and next(rows, None) is None, "archive length")
    check(report["strata"] == strata and report["cells"] == totals, "strata or extra cells")
    verify_scores(rule, report, means)
    print(rule, "verified 1,203,240,960 ballots, 81 intervals and ten decisions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    audit(parser.parse_args().rule)

"""Independent C3k audit. Rebuild the twelve-person roster and mark events online."""

import argparse
import csv
import gzip
import hashlib
import json
from math import exp, lgamma, log, log1p
from pathlib import Path

import numpy as np

from eval.c3i.audit import graph
from eval.c3j.audit import limits

ROOT = Path(__file__).parent
N = 32768
STARTS = ("primary", "split", "opposed")
ENVS = ("shared", "independent", "opposing")
ROUTES = ("0000", "1100", "0011")


def check(ok, key):
    if not ok:
        raise ValueError(f"C3k independent verification failed at {key}")


def private(j, n=N):
    noise = np.random.default_rng([86296, j, 0]).uniform(size=(n, 482))
    a, b = (1-2*(noise[:, :2] >= .5).astype("i1")).T
    roster = np.zeros((n, 12), dtype="i1")
    if j == 0:
        roster[:, -1] = 1
    elif j == 1:
        keys = np.random.default_rng([86296, 1, 1]).uniform(size=(n, 12))
        rank = np.argsort(keys, kind="stable")
        roster[rank < 5] = 1
        roster[(rank >= 5) & (rank < 10)] = -1
    else:
        roster[:] = [1, -1]*6
    indices = {}
    for name, right in zip(ENVS, (a, b, -a), strict=True):
        idx = np.empty((480, n), dtype="i1")
        for g, direction in enumerate((a, right)):
            positive = (noise[:, 2+g::2] < 2/3) == (direction[:, None] == 1)
            idx[g::2] = 4+9*positive.T
        indices[name] = right, idx
    return roster, a, b, indices


def rebuild(net, start, idx, cutoffs, u):
    roster = start.T.copy()
    tape = np.empty_like(idx)
    h, side, d, left, right, wait, back = np.zeros((7, len(start)), dtype="i2")
    for t in range(1, 241):
        actor = 2*((t-1) % 6)
        pos = 2*(t-1)
        for g in (0, 1):
            code = idx[pos+g].copy()
            for source in net.predecessors(actor+g):
                code += roster[source]
            uniform = u[pos+g]
            tape[pos+g] = np.where(uniform < cutoffs[0, code], 1,
                                   np.where(uniform < cutoffs[1, code], -1, 0))
        roster[actor:actor+2] = tape[pos:pos+2]
        unanimous = (roster == roster[0]).all(axis=0) & (roster[0] != 0)
        if t <= 120:
            new = (h == 0) & unanimous
            h[new] = t
            side[new] = roster[0, new]
        elapsed = t-h
        broken = (h > 0) & (d == 0) & (elapsed <= 60) & ~unanimous
        d[broken] = elapsed[broken]
        left[broken], right[broken] = tape[pos:pos+2, broken]
        later = elapsed-d
        found = (d > 0) & (wait == 0) & (later <= 60) & unanimous
        earliest = found & (later == 5)
        check(not (later[found] < 5).any(), "early return")
        check((roster[0, earliest] == -side[earliest]).all() and
              (left[earliest] == right[earliest]).all(), "early switch")
        wait[found] = later[found]
        back[found] = roster[0, found]
    wait[(d != 0) & (wait == 0)] = 61
    d[(h != 0) & (d == 0)] = 61
    return tape.T.copy(), np.column_stack((h, side, d, left, right, wait, back)).astype("i1")


def recount(record, a, b):
    counts = dict.fromkeys(("entered", "survived", "broke", "returned", "same", "solo",
                            "conflict", "reversal", "conflict_reversal"), 0)
    counts["break_pairs"] = [[0]*3 for _ in range(3)]
    for key in ("joint", "switch", "abstain"):
        counts[key] = dict(breaks=0, returns=0, same=0)
    ticks = [0]*62
    returns = [[0, 0] for _ in range(62)]
    for (h, side, d, x, y, wait, back), ga, gb in zip(record.tolist(), a.tolist(), b.tolist(), strict=True):
        if not h:
            continue
        counts["entered"] += 1
        counts["survived"] += d >= 7
        ticks[d] += 1
        if d == 61:
            continue
        counts["broke"] += 1
        choices = [side, 0, -side]
        counts["break_pairs"][choices.index(x)][choices.index(y)] += 1
        if x != side and y != side:
            kind = "joint"
        else:
            vote, group = (x, ga) if y == side else (y, gb)
            kind = "switch" if vote else "abstain"
            if ga != gb:
                counts["solo"] += 1
                counts["conflict"] += group != side
                if vote:
                    counts["reversal"] += 1
                    counts["conflict_reversal"] += group != side
        counts[kind]["breaks"] += 1
        if wait != 61:
            returns[wait][int(back != side)] += 1
            counts["returned"] += 1
            counts["same"] += back == side
            counts[kind]["returns"] += 1
            counts[kind]["same"] += back == side
    counts["restricted_total"] = sum(min(i, 60)*n for i, n in enumerate(ticks))
    counts["median"] = next((i for i in range(1, 61) if counts["entered"] and
                             2*sum(ticks[:i+1]) >= counts["entered"]), None)
    curves = [(t, sum(ticks[t+1:]), *map(sum, zip(*returns[:t+1]))) for t in range(61)]
    return counts, curves


def binomial_tail(k, n, p):
    # At an interior lower endpoint, k is in the upper tail. Start from its
    # log probability, independently of the generator's normalization at the mode.
    log_mass = lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1)+k*log(p)+(n-k)*log1p(-p)
    total = weight = exp(log_mass)
    for j in range(k+1, n+1):
        weight *= (n+1-j)*p/(j*(1-p))
        total += weight
    return total


def verify_interval(row, k, n):
    check((row["k"], row["n"], row["estimate"]) == (k, n, k/n if n else None), "eligibility")
    check(0 <= row["lower"] <= row["upper"] <= 1, "probability limits")
    for x, p in ((k, row["lower"]), (n-k, 1-row["upper"])):
        if x == 0:
            check(p == 0, "boundary")
        else:
            check(0 < p < 1 and abs(binomial_tail(x, n, p)-.00025) < 1e-10, "binomial tail")


def verify_claims(doc):
    rows = [(296, "Survival", "survived", "entered", .50),
            (301, "Departure", "conflict", "solo", .55),
            (306, "Reversal", "conflict_reversal", "reversal", .55),
            (311, "Return", "returned", "broke", .50),
            (316, "Same", "same", "returned", .55)]
    check(len(doc["claims"]) == 5, "claim count")
    for first, label, k, n, mark in rows:
        claim = doc["claims"][f"L{first+'UWRVT'.index(doc['rule'])}"]
        check((claim["metric"], claim["minimum"], len(claim["cells"])) == (label, mark, 4), label)
        for o in ("primary", "split"):
            for route in ("1100", "0011"):
                c = doc["cells"][o]["opposing"][route]
                verify_interval(claim["cells"][o+"/"+route], c[k], c[n])
        records = claim["cells"].values()
        status = "stated"
        if min(row["lower"] for row in records) >= mark:
            status = "reproduced"
        if min(row["upper"] for row in records) < mark:
            status = "refuted"
        check(claim["status"] == status, label)


def audit(rule, folder=ROOT):
    doc = json.loads((folder/f"{rule}.json").read_text())
    check((doc["rule"], doc["worlds"], doc["ticks"]) == (rule, N, 240), "header")
    totals = {}
    with gzip.open(folder/f"{rule}.bin.gz") as f, (folder/f"{rule}.csv").open() as curve:
        rows = csv.reader(curve)
        check(next(rows) == "opening environment route lag still_unanimous returned_same returned_other".split(),
              "header")
        for j, o in enumerate(STARTS):
            start, a, b, signals = private(j)
            check(f.read(N*14) == start.tobytes()+a.tobytes()+b.tobytes(), (o, "inputs"))
            totals[o] = {env: {} for env in ENVS}
            u = np.random.default_rng([86296, j, 2+"UWRVT".index(rule)]).uniform(size=(N, 480)).T.copy()
            for route in ROUTES:
                net = graph(int(route, 2))
                tapes = {}
                for env, (right, idx) in signals.items():
                    tape, record = rebuild(net, start, idx, limits(rule), u)
                    tapes[env] = tape
                    check(record.tobytes() == f.read(N*7), (o, route, env, "events"))
                    counts, values = recount(record, a, right)
                    counts["sha256"] = hashlib.sha256(tape.tobytes()).hexdigest()
                    totals[o][env][route] = counts
                    check(doc["cells"][o][env][route] == counts, (o, env, route, "hash or counts"))
                    for line in values:
                        check(next(rows) == [o, env, route, *map(str, line)], (o, env, route, line[0]))
                for env, mask in (("shared", a == b), ("opposing", a != b)):
                    check(np.array_equal(tapes["independent"][mask], tapes[env][mask]), "mixture")
        check(not f.read(1) and next(rows, None) is None, "extra data")
    check(totals == doc["cells"], "unexpected cells")
    verify_claims(doc)
    print(rule, "verified 424,673,280 ballots, 20 intervals and five decisions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices="UWRVT")
    audit(parser.parse_args().rule)

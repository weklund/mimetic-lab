"""Separate C3i reconstruction using graph edges, voter IDs and scalar cutoffs.

Uses only the earlier C3e scalar response implementation from the lab.
"""

import argparse
import csv
import gzip
import hashlib
import json
from math import isclose, log, sqrt
from pathlib import Path

import networkx as nx
import numpy as np

from eval.c3e.audit import response

ROOT = Path(__file__).parent
N = 32768
RULES = "UWRVT"
ROUTES = [f"{m:04b}" for m in range(16)]
STARTS = ("primary", "split", "opposed")


def graph(mask):
    """Number voter IDs in the order A0, B0, A1, B1, ..., A5, B5."""
    net = nx.DiGraph()
    for voter in range(12):
        slot, chamber = divmod(voter, 2)
        for delay, bit in [(1, 8), (2, 4), (4, 2), (5, 1)]:
            source = 2*((slot-delay) % 6) + (1-chamber if mask & bit else chamber)
            net.add_edge(source, voter, delay=delay)
    return net


def check(ok, key):
    if not ok:
        raise ValueError(f"C3i independent check failed at {key}")


def graphs(folder):
    nets = {}
    with (folder/"routes.csv").open() as file:
        rows = csv.reader(file)
        check(next(rows) == "route cross components shared_per_group age1 age2 age4 age5".split(),
              "census header")
        for route in ROUTES:
            mask = int(route, 2)
            net = graph(mask)
            nets[route] = net
            groups = list(nx.strongly_connected_components(net))
            expected = [6, 6] if mask in (0, 9) else [12]
            check(sorted(map(len, groups)) == expected, (route, "reach"))
            check(all(net.in_degree(v) == net.out_degree(v) == 4 for v in net), "degrees")
            check(nx.number_of_selfloops(net) == 0, "self")
            old = [set(), set()]
            visits = {}
            shared = set()
            for t in range(120):
                for g in range(2):
                    incoming = sorted((attr["delay"], s) for s, _, attr in
                                      net.in_edges(2*(t % 6)+g, data=True))
                    check([d for d, _ in incoming] == [1,2,4,5], "ages")
                    sources = ["other" if v % 2 != g else "own" for _, v in incoming]
                    check(sources.count("other") == mask.bit_count(), "cross count")
                    posts = {(t-d, v) for d, v in incoming}
                    if t:
                        shared.add(len(posts & old[g]))
                    old[g] = posts
                    for d, v in incoming:
                        check(v//2 == (t-d) % 6, "wrong author")
                        visits.setdefault((t-d, v), []).append(d)
            for t in range(115):
                for g in range(2):
                    check(visits[t, 2*(t % 6)+g] == [1,2,4,5], "exposure")
            check(len(shared) == 1, "overlap")
            row = [route, str(mask.bit_count()), str(len(groups)), str(shared.pop()), *sources]
            check(next(rows) == row, (route, "census"))
        check(next(rows, None) is None, "extra rows")
    return nets


def private_inputs(j):
    u = np.random.default_rng([84216, j, 0]).uniform(size=(N, 241))
    h = np.where(u[:, 0] < .5, 1, -1)
    matches = u[:, 1:] < 2/3
    idx = np.where(matches == (h[:, None] == 1), 13, 4).astype(np.int8)
    roster = np.zeros((N, 12), dtype=np.int8)
    if j == 0:
        roster[:, 11] = 1
    if j == 1:
        key = np.random.default_rng([84216, 1, 1]).uniform(size=(N, 12))
        roster = np.array([1]*5+[-1]*5+[0]*2, dtype=np.int8)[np.argsort(key, kind="stable")]
    if j == 2:
        roster[:] = [1, -1]*6
    return roster, h, idx.T.copy()


def voting(rule, j):
    limits = []
    for sign in (-1, 1):
        for raw in range(-4, 5):
            a = 2**((sign+response(rule, 1.75*raw))/2)
            limits.append((a*a/(1+a)**2, (1+a*a)/(1+a)**2))
    rng = np.random.default_rng([84216, j, "OUWRVT".index(rule)+2])
    return np.array(limits).T, rng.uniform(size=(N, 240)).T.copy()


def rebuild(net, start, h, idx, limits, u):
    n = len(h)
    roster = start.T.copy()
    tape = np.empty((240, n), dtype=np.int8)
    first = np.full((5, n), 121, dtype=np.uint8)
    target = np.zeros(n, dtype=np.int8)
    streak = np.zeros(n, dtype=np.int16)
    held = np.zeros(n, dtype=bool)
    halves = list(nx.strongly_connected_components(net)) if net is not None else []
    if len(halves) != 2:
        first[4] = 255
    curve = []
    for t in range(120):
        actor = 2*(t % 6)
        for g in (0, 1):
            i = 2*t+g
            score = idx[i].copy()
            if net is not None:
                for v in net.predecessors(actor+g):
                    score += roster[v]
            tape[i] = 2*(u[i] < limits[0, score]).astype(np.int8) - (u[i] < limits[1, score])
        roster[actor:actor+2] = tape[2*t:2*t+2]
        left, right = roster[::2], roster[1::2]
        left_ok = (left == 1).all(axis=0) | (left == -1).all(axis=0)
        right_ok = (right == 1).all(axis=0) | (right == -1).all(axis=0)
        same = left_ok & right_ok & (left[0] == right[0])
        opp = left_ok & right_ok & (left[0] != right[0])
        new = same & (first[0] == 121)
        target[new] = left[0, new]
        masks = [same, opp, left_ok, right_ok]
        if len(halves) == 2:
            diff = roster[list(halves[0])].sum(axis=0)-roster[list(halves[1])].sum(axis=0)
            masks.append(abs(diff) == 12)
        for stamp, mask in enumerate(masks):
            first[stamp, mask & (first[stamp] == 121)] = t+1
        streak = (streak+1)*same
        held |= streak >= 7
        curve.append((t+1, int(same.sum()), int((first[0] <= 120).sum()),
                      int(opp.sum()), int((first[1] <= 120).sum())))
    flags = np.zeros(n, dtype="u1")
    for bit, m in enumerate((target == 1, target == -1, target == h, held, same, opp)):
        flags[m] |= 1 << bit
    record = np.vstack((first, flags)).T.tobytes()
    hit, opposed, a, b, comp = first <= 120
    counts = dict(hit=hit, opposed=opposed, opposed_only=opposed & ~hit,
                  opposed_first=hit & (first[1] < first[0]), hit_first=opposed & (first[0] < first[1]),
                  terminal=same, terminal_opposed=opp, both_internal=a & b, internal_a=a, internal_b=b,
                  alex=target == 1, casey=target == -1, aligned=target == h, sustained=held)
    if len(halves) == 2:
        counts["component_opposed"] = comp
    totals = {k: int(m.sum()) for k, m in counts.items()}
    totals["sha256"] = hashlib.sha256(tape.T.copy().tobytes()).hexdigest()
    return record, totals, curve, np.stack((hit, opposed)).astype(np.int8)


SIZES = ["0001 0010 0100 1000", "0011 0101 0110 1010 1100",
         "0111 1011 1101 1110", "1111"]
MEANS = ["One", "Two", "Three", "1111"]


def contrasts(matrix):
    # Form differences before averaging over paired worlds.
    def diff(a, b, index=0):
        treatment = np.mean([matrix[k][index] for k in a.split()], axis=0)
        baseline = np.mean([matrix[k][index] for k in b.split()], axis=0)
        return float((treatment-baseline).mean())
    d = {key: diff(key, "0000") for key in ROUTES[1:]}
    d.update({label: diff(routes, "0000") for label, routes in zip(MEANS, SIZES, strict=True)})
    d["Matched"] = diff("1100 0011", "0000")
    d["Reach"] = diff("0110 0101 1010", "1001")
    d["Opposition"] = diff("0000", "0011 1100", 1)
    d["Extra"] = diff("1111", SIZES[0])
    return d


def verify_scores(rule, report, means):
    half = sqrt(2*log(13200)/N)
    limits = {}
    for o, rows in means.items():
        stored = report["effects"][o]
        check(len(rows) == 22 and rows.keys() == stored.keys(), "contrast names")
        for k, value in rows.items():
            lo, hi = value-half, value+half
            for label, x in (("estimate", value), ("lower", lo), ("upper", hi)):
                check(isclose(stored[k][label], x, rel_tol=0, abs_tol=1e-14), (o, k, label))
            limits[o, k] = (lo, hi)
    targets = {216: "One", 221: "Matched", 226: "Reach", 231: "Opposition",
               236: "Matched", 241: "Extra"}
    claims = {}
    for number, key in targets.items():
        names = ["opposed"] if number == 236 else ["primary", "split"]
        good, bad = True, False
        for o in names:
            lo, hi = limits[o, key]
            if number == 241:
                good &= max(abs(lo), abs(hi)) <= .05
                bad |= lo > .05 or hi < -.05
            else:
                good &= lo >= .05
                bad |= hi < .05
        status = "refuted" if bad else "reproduced" if good else "stated"
        claims[f"L{number+RULES.index(rule)}"] = dict(metric=key, openings=names, status=status)
    check(claims == report["claims"], "claim decisions")
    for label, sets in (("lowest_mean", MEANS), ("lowest_every", SIZES)):
        passed = [i for i, names in enumerate(sets, 1)
                  if min(limits[o, k][0] for o in STARTS[:2] for k in names.split()) >= .05]
        check(report[label] == min(passed, default=None), label)


def audit(rule, folder=ROOT):
    nets = graphs(folder)
    report = json.loads((folder/f"{rule}.json").read_text())
    check((report["rule"], report["worlds"], report["ticks"]) == (rule, N, 120), "header")
    totals, means = {}, {}
    with gzip.open(folder/f"{rule}.bin.gz") as data, (folder/f"{rule}.csv").open() as table:
        rows = csv.reader(table)
        check(next(rows) == "opening route tick unanimous ever_hit opposing ever_opposed".split(),
              "curve header")
        for j, opening in enumerate(STARTS):
            start, h, idx = private_inputs(j)
            check(start.tobytes() == data.read(N*12), "start")
            totals[opening] = {}
            matrix = {}
            main = voting(rule, j)
            for key in (["O"] if rule == "U" else []) + ROUTES:
                limits, u = voting("O", j) if key == "O" else main
                events, cell, curve, matrix[key] = rebuild(nets.get(key), start, h, idx, limits, u)
                check(events == data.read(6*N), (opening, key, "events"))
                check(cell == report["cells"][opening][key], (opening, key, "counts or hash"))
                totals[opening][key] = cell
                for line in curve:
                    check(next(rows) == [opening, key, *map(str, line)], (opening, key, line[0]))
            means[opening] = contrasts(matrix)
        check(not data.read(1) and next(rows, None) is None, "extra rows")
    check(totals == report["cells"], "extra cells")
    verify_scores(rule, report, means)
    print(rule, "verified", sum(map(len, totals.values()))*N*240, "ballots and 66 intervals")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    audit(parser.parse_args().rule)

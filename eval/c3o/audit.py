"""Independent C3o voter-ID reconstruction, clock audit and decision recount."""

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
RULES = "UWRVT"
ARMS = "P L P1 L1 P2 L2 P3 L3 P4 L4 P5 L5 HA HO".split()
KEYS = [(r, v) for r in ("0000", "1100", "0011") for v in "AB"]


def check(ok, label):
    if not ok:
        raise ValueError(f"C3o audit failed at {label}")


def noise(rule, b, n):
    def draw(s, count):
        return np.random.default_rng([90500, b, s]).uniform(size=(n, count))
    match = draw(0, 240) < 2/3
    match[:, 1::2] = ~match[:, 1::2]
    dates = np.where(draw(6, 4) < .5, [6, 18, 6, 18], [12, 24, 12, 24]).astype("u1")
    return (4+9*match.T).astype("i1", order="C"), draw(1+RULES.index(rule), 240).T.copy(), dates


def draw(net, roster, t, idx, u, cut):
    slot = 2*((t-1) % 6)
    choice = np.empty((2, roster.shape[1]), dtype="i1")
    for j in (0, 1):
        i = 2*t-2+j
        key = idx[i].copy()
        for source in net.predecessors(slot+j):
            key += roster[source]
        choice[j] = np.where(u[i] < cut[0, key], 1, np.where(u[i] < cut[1, key], -1, 0))
    return slot, choice


def prefix(net, voter, arm, idx, u, dates, cut):
    g = int(voter == "B")
    roster = np.ones((12, len(dates)), dtype="i1")
    if arm == "P":
        roster[10+g] = -1
    path = np.empty((96, len(dates)), dtype="i1")
    path[:2] = roster[10:]
    for t in range(1, 48):
        slot, pair = draw(net, roster, t, idx, u, cut)
        if t == 30:
            pair[g] = -1
        elif slot == 10 and arm == "P":
            pair[g, (dates[:, 2*g:2*g+2] == t).any(axis=1)] = -1
        roster[slot:slot+2] = pair
        path[2*t:2*t+2] = pair
    return roster, path.T.copy()


def edit(starts, arm):
    if arm in ("HA", "HO"):
        result = starts["L"].copy()
        # Tick 45 used voters 4,5 and tick 42 used voters 10,11.
        result[4:6] = -1 if arm == "HA" else 1
        result[10:] = -result[4:6]
        return result
    source = arm[0]
    opposite = "P" if source == "L" else "L"
    depth = int(arm[1]) if len(arm) == 2 else 0
    result = starts[source].copy()
    for age in range(1, depth+1):
        slot = 2*((47-age) % 6)
        result[slot:slot+2] = starts[opposite][slot:slot+2]
    return result


def suffix(net, roster, idx, u, cut):
    n = roster.shape[1]
    path = np.empty((158, n), dtype="i1")
    path[:12] = np.roll(roster, 2, axis=0)
    record = np.zeros((5, n), dtype="u1")
    curve = []
    for t in range(48, 121):
        slot, pair = draw(net, roster, t, idx, u, cut)
        roster[slot:slot+2] = pair
        path[2*(t-42):2*(t-41)] = pair
        total = roster.sum(axis=0, dtype="i1")
        a, o = total == -12, total == 12
        count = (pair == -1).sum(axis=0, dtype="u1")
        if 53 <= t <= 64:
            record[0] += a
            record[1] += o
        if t >= 109:
            record[2] += a
            record[3] += o
        if t == 49:
            record[4] = count
        curve.append([int(a.sum()), int(o.sum()), int(count.sum())])
    return path.T.copy(), record.T.copy(), np.array(curve)


def recount(doc, rule, rows):
    checks = {(e["route"], e["voter"], e["treatment"], e["control"], e["field"]): e
              for e in doc["effects"]}
    check(len(checks) == len(doc["effects"]) == 222, "contrast count")
    margins = {start: [] for start in range(483, 558, 5)}
    for group, (route, voter) in enumerate(KEYS):
        data = {}
        for arm, block in zip(ARMS, rows[group], strict=True):
            a, o, x, y, b = block.astype("i2").T
            data[arm] = {"E": (a-o)/24, "L": (x-y)/24, "D": (12-x-y)/12, "B": b/2}
        pairs = [("P", "L", 0), ("HA", "HO", 6)]
        for k in range(1, 6):
            pairs.extend([("P"+str(k), "L", k), ("P", "L"+str(k), k)])
        for a, b, depth in pairs:
            for f in ("ELDB" if depth == 6 else "ELD"):
                row = checks.pop((route, voter, a, b, f))
                check(row["depth"] == ("H" if depth == 6 else str(depth)), "depth")
                d = data[a][f]-data[b][f]
                scale = dict(E=24, L=24, D=12, B=2)[f]
                raw = np.rint(d*scale).astype("i8")
                check(int(raw.sum()) == row["total"] and int((raw**2).sum()) == row["squares"],
                      "paired sufficient statistics")
                n = len(d)
                m, var = float(d.mean()), float(d.var(ddof=1))
                width = 2*(sqrt(2*(var/4)*log(88800)/n)+7*log(88800)/(3*(n-1)))
                for key, val in [("estimate", m), ("variance", var),
                                 ("lower", m-width), ("upper", m+width)]:
                    check(isclose(row[key], val, rel_tol=0, abs_tol=1e-13), key)
                if route == "0000" or depth == 5:
                    continue
                if depth in (0, 6):
                    start = ({"E": 483, "L": 488, "D": 493} if depth == 0 else
                             {"B": 538, "E": 543, "L": 548, "D": 553})[f]
                    margins[start].append((.01-abs(m) if f == "D" else m-.01, width))
                elif f == "L":
                    margins[493+5*depth].append((m-.01, width))
                    margins[513+5*depth].append((.01-abs(m), width))
    check(not checks, "extra contrast")
    predicted = {}
    for start, cells in margins.items():
        check(len(cells) == (8 if 498 <= start <= 533 else 4), "claim coverage")
        predicted["L"+str(start+RULES.index(rule))] = (
            "reproduced" if all(m >= w for m, w in cells) else
            "refuted" if any(m < -w for m, w in cells) else "stated")
    check(predicted == doc["claims"], "decisions")


def audit(rule, folder=ROOT, blocks=16, size=16384):
    n = blocks*size
    doc = json.loads((folder/f"{rule}.json").read_text())
    check((doc["worlds"], doc["rule"], doc["cut"], doc["ticks"]) == (n, rule, 47, 120), "metadata")
    raw = gzip.decompress((folder/f"{rule}.bin.gz").read_bytes())
    dates = np.frombuffer(raw, "u1", 4*n).reshape(n, 4)
    cuts = np.frombuffer(raw, "i1", 144*n, offset=4*n).reshape(6, 2, n, 12)
    rows = np.frombuffer(raw, "u1", offset=148*n).reshape(6, 14, n, 5)
    hashes = {(i, a): hashlib.sha256() for i in range(6) for a in ARMS}
    prefixes = {(i, a): hashlib.sha256() for i in range(6) for a in "PL"}
    curves = np.zeros((6, 14, 73, 3), dtype="i8")
    cut = limits(rule)
    for b in range(blocks):
        sl = slice(b*size, (b+1)*size)
        idx, u, calendar = noise(rule, b, size)
        check(np.array_equal(calendar, dates[sl]), "calendar")
        for i, (route, voter) in enumerate(KEYS):
            net = graph(int(route, 2))
            starts, saved = {}, {}
            for j, arm in enumerate("PL"):
                starts[arm], path = prefix(net, voter, arm, idx, u, calendar, cut)
                prefixes[i, arm].update(path.tobytes())
                check(np.array_equal(path[:, -12:], cuts[i, j, sl]), "cut state")
            for j, arm in enumerate(ARMS):
                state = edit(starts, arm)
                path, rec, curve = suffix(net, state, idx, u, cut)
                check(np.array_equal(rows[i, j, sl], rec), "outcome counts")
                hashes[i, arm].update(path.tobytes())
                curves[i, j] += curve
                if arm in ("P", "L", "HA"):
                    saved[arm] = path
                if arm in ("P5", "L5"):
                    other = "L" if arm == "P5" else "P"
                    check(np.array_equal(path[:, 2:], saved[other][:, 2:]), "same future")
                if arm == "HO":
                    ha = saved["HA"]
                    check(np.array_equal(ha[:, 2:6], path[:, 2:6]) and
                          np.array_equal(ha[:, 8:14], path[:, 8:14]), "same panel and next vote")
                    for g in (0, 1):
                        check(np.array_equal(np.sort(ha[:, g:12:2]), np.sort(path[:, g:12:2])),
                              "group totals")
    with (folder/f"{rule}.csv").open() as f:
        lines = iter(list(csv.reader(f)))
    check(next(lines) == "route voter arm tick alternative original new_alternative".split(), "header")
    cells, prior = {}, {}
    for i, (route, voter) in enumerate(KEYS):
        key = route+"/"+voter
        prior[key] = {a: prefixes[i, a].hexdigest() for a in "PL"}
        cells[key] = {}
        for j, arm in enumerate(ARMS):
            totals = dict(zip(("EA", "EO", "LA", "LO", "B"), map(int, rows[i, j].sum(axis=0)), strict=True))
            cells[key][arm] = dict(**totals, sha256=hashes[i, arm].hexdigest())
            for t, counts in enumerate(curves[i, j], 48):
                check(next(lines) == [route, voter, arm, str(t), *map(str, counts)], "curve")
    check(next(lines, None) is None and cells == doc["cells"] and prior == doc["prefixes"],
          "prefixes, cells or hashes")
    recount(doc, rule, rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    rule = parser.parse_args().rule
    audit(rule)
    print(rule, "verified all clocks, ballots, transplants, controls, 222 intervals and 15 decisions")

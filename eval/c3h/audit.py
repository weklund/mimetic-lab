"""Independent C3h reconstruction from dates, signal draws and a voter roster.

No C3h simulation, scoring or schedule functions are imported here.
"""

import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter
from itertools import combinations
from math import log, sqrt
from pathlib import Path

import numpy as np

from eval.c3e.audit import response
from eval.c3f.audit import survival

HERE = Path(__file__).parent
N = 16384
RULES = "UWRVT"
OPENINGS = ("primary", "split")


def require(ok, key):
    if not ok:
        raise ValueError(f"C3h audit failed at {key}")


def schedules(root):
    """Enumerate by bit mask. Discover partners by checking all unordered pairs."""
    ages = {}
    keys = {}
    residue = {}
    for mask in range(1 << 11):
        if mask.bit_count() != 4:
            continue
        a = [j+1 for j in range(11) if mask & (1 << j)]
        name = "".join("123456789AB"[k-1] for k in a)
        ages[name] = a
        shared = (mask & (mask << 1)).bit_count()
        keys[name] = min(a), max(a), sum(a), shared
        residue[name] = any(len({k % d for k in a}) == 1 for d in (2, 3))
        last = set()
        viewers = Counter()
        for t in range(1, 241):
            panel = {t-j for j in a}
            require(t == 1 or len(panel & last) == shared, (name, t))
            require(sum(t-p for p in panel) == sum(a), "lag total")
            require(len({p % 12 for p in panel} | {t % 12}) == 5, "actor")
            viewers.update(panel)
            last = panel
        require(all(viewers[d] == 4 for d in range(1, 230)), "reach")
    counts = Counter(keys.values())
    require(Counter(counts.values()) == {1: 213, 2: 57, 3: 1}, "strata")
    with (root/"schedules.csv").open() as f:
        rows = list(csv.reader(f))
    require(rows[0] == "id first last age_sum shared inner_gap stratum_size aligned".split(),
            "schedule columns")
    require(rows[1:] == [[s, *map(str, (*keys[s], a[2]-a[1], counts[keys[s]], int(residue[s])))]
                         for s, a in sorted(ages.items())], "schedule census")
    pairs = {}
    for x, y in combinations(sorted(ages), 2):
        if keys[x] != keys[y]:
            continue
        # With both outer lags fixed the larger second lag gives the narrower gap.
        narrow, wide = sorted((x, y), key=lambda s: -ages[s][1])
        pairs[f"{narrow}-{wide}"] = (narrow, wide, not (residue[x] or residue[y]),
                                     1 if counts[keys[x]] == 3 else 3)
    with (root/"pairs.csv").open() as f:
        rows = list(csv.reader(f))
    require(rows == [["narrow", "wide", "keep", "thirds"]] +
            [[n, w, str(int(keep)), str(units)] for n, w, keep, units in sorted(pairs.values())],
            "matched pairs")
    require(len(pairs) == 60 and sum(row[2] for row in pairs.values()) == 50, "pair count")
    return {k: ages[k] for k in sorted(ages) if counts[keys[k]] > 1}, pairs


def signals(j):
    def rng(k):
        return np.random.default_rng([83191, j, k])
    private = rng(0).uniform(size=(N, 241))
    h = np.where(private[:, 0] < .5, 1, -1)
    columns = np.where(private[:, 1:] < 2/3, h[:, None], -h[:, None])
    start = np.zeros((N, 12), dtype=np.int8)
    start[:, -1] = 1
    if j == 1:
        order = np.argsort(rng(1).uniform(size=start.shape), kind="stable")
        start = np.array([1]*5 + [-1]*5 + [0]*2, dtype=np.int8)[order]
    return start, h, np.where(columns.T > 0, 13, 4).astype(np.int8).copy()


def ballots(j, rule):
    """Scalar cutoffs indexed by private sign and the sum of visible posts."""
    table = []
    for x in (-1, 1):
        for s in range(-4, 5):
            a = 2**((x + response(rule, s*1.75))/2)
            table.append((a*a/(1+a)**2, (1+a*a)/(1+a)**2))
    rng = np.random.default_rng([83191, j, "OUWRVT".index(rule)+2])
    return np.array(table).T, rng.random((N, 240)).T.copy()


def reconstruct(start, h, private, cuts, draws, lags):
    """Replace voters in place. Recount targets and streaks at each update."""
    roster = start.T.copy()
    n = len(h)
    tape = np.empty((240, n), dtype=np.int8)
    target = np.zeros(n, dtype=np.int8)
    first = np.full(n, 241, dtype=np.uint8)
    consecutive = np.zeros(n, dtype=np.int16)
    sustained = np.zeros(n, dtype=bool)
    curve = []
    for t in range(240):
        idx = private[t].copy()
        for lag in lags:
            idx += roster[(t-lag) % 12]
        vote = (draws[t] < cuts[0, idx]).astype(np.int8)*2 - (draws[t] < cuts[1, idx])
        roster[t % 12] = tape[t] = vote
        unanimous = (roster == 1).all(axis=0) | (roster == -1).all(axis=0)
        new = unanimous & (target == 0)
        first[new] = t+1
        target[new] = vote[new]
        consecutive = (consecutive+1)*unanimous
        sustained |= consecutive >= 13
        curve.append((t+1, int(unanimous.sum()), int(np.count_nonzero(target))))
    flags = ((target == 1)*1 + (target == -1)*2 + (target == h)*4 +
             sustained*8 + unanimous*16)
    record = np.stack([first, flags], axis=1).astype("u1").tobytes()
    cell = dict(sha256=hashlib.sha256(tape.T.copy().tobytes()).hexdigest(),
                hit=int(np.count_nonzero(target)), alex=int((target == 1).sum()),
                casey=int((target == -1).sum()), aligned=int((target == h).sum()),
                time=int(first.sum()), by12=int((first <= 12).sum()),
                sustained=int(sustained.sum()), terminal=int(unanimous.sum()))
    return record, curve, cell, (target != 0).astype(np.int8)


def audit_effects(hits, pairs):
    radius = sqrt(log(49600)/32768)

    def interval(value, w):
        return dict(estimate=value, lower=value-w*radius, upper=value+w*radius)

    def summarize(diff, changed, denominator):
        return dict(D=interval(int(diff.sum())/denominator, 2),
                    Q=interval(int(changed.sum())/denominator, 1))

    out = {}
    full = np.zeros((2, N), dtype=np.int16)
    filtered = np.zeros_like(full)
    for key, (narrow, wide, keep, units) in pairs.items():
        d = hits[narrow]-hits[wide]
        both = np.stack((d, abs(d)))
        full += both*units
        if keep:
            filtered += both
        out[key] = dict(gained=int((d == 1).sum()), lost=int((d == -1).sum()),
                        **summarize(*both, N))
    out["mean"] = summarize(*full, 174*N)
    out["filtered"] = summarize(*filtered, 50*N)
    return out


def audit_claims(rule, pairs, effects):
    decisions = {}
    for number, keys in [(191, ["1569-1389"]), (196, ["mean"]), (201, list(pairs)),
                         (206, [k for k, row in pairs.items() if row[2]]), (211, ["mean"])]:
        passed = failed = 0
        for o in OPENINGS:
            for key in keys:
                row = effects[o][key]
                if number < 211:
                    lo, hi = row["D"]["lower"], row["D"]["upper"]
                    passed += max(abs(lo), abs(hi)) <= .05
                    failed += lo > .05 or hi < -.05
                elif rule in ("R", "V"):
                    passed += row["Q"]["lower"] >= .10
                    failed += row["Q"]["upper"] < .10
                else:
                    passed += row["Q"]["upper"] <= .05
                    failed += row["Q"]["lower"] > .05
        count = 2*len(keys)
        status = "reproduced" if passed == count else "refuted" if failed else "stated"
        decisions[f"L{number+RULES.index(rule)}"] = dict(
            status=status, passed=passed, failed=failed, unresolved=count-passed-failed,
            components=count)
    return decisions


def audit(rule, root=HERE):
    panels, pairs = schedules(root)
    if rule == "U":
        panels = {"O": [], **panels}
    alive = {k: p for k, p in survival().items() if k[0] == rule or
             (rule == "U" and k[0] == "O")}
    result = json.loads((root/f"{rule}.json").read_text())
    require((result["rule"], result["groups"], result["steps"]) == (rule, N, 240), "dimensions")
    require(result["survival"] == alive, "conditional survival")
    cells, effects = {}, {}
    with gzip.open(root/f"{rule}.bin.gz") as data, gzip.open(root/f"{rule}.csv.gz", "rt") as f:
        rows = csv.reader(f)
        require(next(rows) == "opening panel update unanimous ever".split(), "header")
        for j, o in enumerate(OPENINGS):
            start, h, private = signals(j)
            require(data.read(12*N) == start.tobytes(), "opening")
            main = ballots(j, rule)
            hits, cells[o] = {}, {}
            for name, lags in panels.items():
                table, draws = main if name != "O" else ballots(j, "O")
                record, curve, cell, hits[name] = reconstruct(start, h, private, table, draws, lags)
                require(cell == result["cells"][o][name], (o, name, "ballot hash or count"))
                require(data.read(N*2) == record, (o, name, "events"))
                cells[o][name] = cell
                for t, now, ever in curve:
                    require(next(rows) == [o, name, str(t), str(now), str(ever)], (o, name, t))
            effects[o] = audit_effects(hits, pairs)
        require(not data.read(1) and next(rows, None) is None, "extra records")
    require(result["cells"] == cells, "cell keys")
    require(result["effects"] == effects, "intervals")
    require(result["claims"] == audit_claims(rule, pairs, effects), "decisions")
    print(rule, "verified", 2*len(panels)*N*240, "ballots, 248 intervals and five decisions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    audit(parser.parse_args().rule)

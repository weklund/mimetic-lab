"""Audit C3e from signed rosters and archived trits without the generator or scorer."""

import csv
import gzip
import hashlib
import json
from itertools import combinations
from math import isclose, log, sqrt
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
N = 16384
RULES = "UWRVT"
PANELS = "A4 A7 A11 S4 S7 S11 R4 R7 R11 C".split()
SAMPLES = list(combinations(range(11), 4))


def require(ok, key):
    if not ok:
        raise ValueError(f"C3e audit failed at {key}")


def unpack(data, n=N):
    raw = np.frombuffer(data, dtype=np.uint8).reshape(n, 48)
    require(raw.max() < 243, "invalid packed byte")
    votes = np.empty((n, 240), dtype=np.int8)
    for i in range(5):
        votes[:, i::5] = (raw // 3**i) % 3
    votes[votes == 2] = -1
    return votes


def scaled(panel, value):
    if panel == "C":
        return min(4, max(-4, value))
    if panel == "O":
        return 0
    return int(panel[1:])*value / (11 if panel.startswith("A") else 4)


def response(rule, d):
    # The five sums of squared magnitudes at doses 1 through 4.
    q = abs(d)
    shape = {"O": 0, "U": 1, "W": sqrt(q), "R": q,
             "V": q*q, "T": int(q >= 3)}[rule]
    norm = {"O": 1, "U": 4, "W": 10, "R": 30, "V": 354, "T": 2}[rule]
    return (1 if d > 0 else -1 if d < 0 else 0)*shape*4/sqrt(norm)


def generator(j, stream):
    return np.random.default_rng([80141, j, stream])


def scalar(setting, panel, rule, start, votes, private, selection):
    """Check four complete histories per cell against a scalar queue."""
    cutoff = generator(setting, "OUWRVT".index(rule)+3).uniform(size=(N, 240))
    for i in (0, 1, N//2, N-1):
        queue = start[i].tolist()
        h = 1 if private[i, 0] < .5 else -1
        for t in range(240):
            queue.pop(0)
            if panel.startswith("S"):
                s = sum(queue[k] for k in SAMPLES[selection[i, t]])
            elif panel.startswith("R"):
                s = sum(queue[-4:])
            else:
                s = sum(queue)
            x = h if private[i, 1+t] < 2/3 else -h
            a = 2**((x + response(rule, scaled(panel, s)))/2)
            u = cutoff[i, t]*(a + 1/a + 2)
            choice = 1 if u < a else -1 if u < a + 1/a else 0
            require(choice == votes[i, t], (setting, panel, rule, i, t))
            queue.append(choice)


def recount(start, votes, h, panel, rule, selection):
    """Visit actors by ID. Count supporters on each side after each update."""
    n = len(start)
    roster = start.T.copy()
    hist = np.zeros(12, dtype=np.int64)
    streak = np.zeros(n, dtype=np.int16)
    held = np.zeros(n, dtype=bool)
    target = np.zeros(n, dtype=np.int8)
    time = np.full(n, 241, dtype=np.int16)
    curve = []
    groups = np.arange(n)
    # Sample rank zero is the next scheduled person after the actor.
    order = (1 + np.asarray(SAMPLES) + np.arange(12)[:, None, None]) % 12
    for t, vote in enumerate(votes.T):
        actor = t % 12
        if panel[0] == "S":
            ids = order[actor, selection[:, t]]
            raw = roster[ids.T, groups].sum(axis=0, dtype=np.int8)
        elif panel[0] == "R":
            raw = sum(roster[actor-j] for j in range(1, 5))
        elif panel == "O":
            raw = np.zeros(n, dtype=np.int8)
        else:
            raw = roster.sum(axis=0, dtype=np.int8) - roster[actor]
        hist += np.bincount(abs(raw), minlength=12)
        roster[actor] = vote
        a = (roster == 1).sum(axis=0, dtype=np.int8) == 12
        c = (roster == -1).sum(axis=0, dtype=np.int8) == 12
        now = a | c
        new = now & (target == 0)
        time[new] = t + 1
        target[new] = vote[new]
        streak = (streak + 1)*now
        held |= streak == 13
        curve.append((t+1, int(now.sum()), int(np.count_nonzero(target))))
    doses = [scaled(panel, k) for k in range(12)]
    weights = [response(rule, d) for d in doses]
    return dict(hit=int(np.count_nonzero(target)), alex=int(np.count_nonzero(target == 1)),
                casey=int(np.count_nonzero(target == -1)), aligned=int(np.count_nonzero(target == h)),
                by12=int(np.count_nonzero(time <= 12)), terminal=int(now.sum()), time=int(time.sum()),
                sustained=int(held.sum()), raw_abs=hist.tolist(),
                mean_abs_lead=round(float(hist @ doses)/(n*240), 10),
                mean_abs_pressure=round(float(hist @ weights)/(n*240), 10)), curve

def decisions(cells, observed, allocation):
    """All uncertainty widths are fixed, so independent cell totals suffice."""
    n = N*5
    results = {}
    def average_counts(name, metric):
        return {p: sum(cells[f"{name}/{p}/{r}"][metric] for r in RULES) for p in PANELS}

    def verify(number, goal, estimates, metric="hit", band=False, span=2):
        parts = {}
        for label, numerator in estimates.items():
            mean = numerator/n
            radius = sqrt(log(2*19/.05)*span**2/(2*N))
            lo, hi = mean-radius, mean+radius
            if band:
                state = ("reproduced" if lo >= -goal and hi <= goal else
                         "refuted" if lo > goal or hi < -goal else "stated")
            else:
                state = "reproduced" if lo >= goal else "refuted" if hi < goal else "stated"
            parts[label] = dict(estimate=mean, lower=lo, upper=hi, status=state)
        status = min((part["status"] for part in parts.values()),
                     key=("refuted", "stated", "reproduced").index)
        results[f"L{number}"] = dict(parts=parts, status=status, metric=metric,
                                      minimum=-goal if band else goal,
                                      maximum=goal if band else None)

    require(set(allocation) == {"primary", "split"}, "openings")
    for name in allocation:
        z = average_counts(name, "hit")
        v4, v11 = z["A4"]-z["S4"], z["A11"]-z["S11"]
        weight = ((z["S11"]-z["S4"])+(z["A11"]-z["A4"]))/2
        vis = (v4+v11)/2
        expected = dict(weight=weight/n, visibility=vis/n, dominance=(weight-abs(vis))/n,
                        sampling=(z["S4"]-z["R4"])/n, diagonal=(z["A11"]-z["R4"])/n,
                        recent_weight=(z["R11"]-z["R4"])/n,
                        sampling_high=(z["S11"]-z["R11"])/n, visibility_high=v11/n)
        require(allocation[name] == expected, name)
        if name == "split":
            verify(151, .15, {"*A11-S4": weight+vis, "*S11-A4": weight-vis})
            continue
        verify(141, .30, {"A11-R4": z["A11"]-z["R4"]})
        verify(142, .20, {"A11-A4": z["A11"]-z["A4"]})
        verify(143, .20, {"S11-S4": z["S11"]-z["S4"]})
        verify(144, .15, {"A11-S4": weight+vis, "S11-A4": weight-vis})
        verify(145, .05, {"A4-S4": v4, "A11-S11": v11}, band=True)
        verify(146, .05, {"A7-S7": z["A7"]-z["S7"]})
        verify(147, .10, {"A11-S11-A4+S4": v11-v4}, band=True, span=4)
        verify(148, .05, {"R"+w+"-S"+w: z["R"+w]-z["S"+w]
                          for w in ("4", "7", "11")}, band=True)
        stable = average_counts(name, "sustained")
        time = average_counts(name, "time")
        verify(149, .15, {f"{p}11-{p}4": stable[p+"11"]-stable[p+"4"]
                          for p in "AS"}, "sustained")
        verify(150, 24, {f"{p}4-{p}11": time[p+"4"]-time[p+"11"]
                         for p in "AS"}, "time", span=480)
        verify(152, .05, {"C-A4": z["C"]-z["A4"]})
    require(set(results) == set(observed), "claim keys")
    for key, row in results.items():
        match = observed[key]
        require(row.keys() == match.keys() and row["parts"].keys() == match["parts"].keys(), key)
        for field in ("minimum", "maximum", "metric", "status"):
            require(row[field] == match[field], (key, field))
        for label, part in row["parts"].items():
            for field, value in part.items():
                other = match["parts"][label][field]
                require(value == other if field == "status" else
                        isclose(value, other, abs_tol=1e-12, rel_tol=0), (key, label, field))


def audit(folder=HERE):
    result = json.loads((folder/"results.json").read_text())
    require(result["groups_per_cell"] == N and result["updates"] == 240, "size")
    cells, hashes = {}, {}
    with (folder/"trajectories.csv").open() as f:
        reader = csv.reader(f)
        require(next(reader) == "opening panel rule update unanimous ever".split(), "columns")
        for j, name in enumerate(("primary", "split")):
            digest = hashlib.sha256()
            private = generator(j, 0).uniform(size=(N, 241))
            h = np.where(private[:, 0] < .5, 1, -1)
            start = np.zeros((N, 12), dtype=np.int8)
            start[:, 11] = 1
            if j == 1:
                order = np.argsort(generator(j, 1).uniform(size=(N, 12)), kind="stable")
                start = np.array([1]*5 + [-1]*5 + [0, 0], dtype=np.int8)[order]
            selection = generator(j, 2).integers(330, size=(N, 240), dtype="i4")
            with gzip.open(folder/f"{name}.bin.gz") as data:
                raw = data.read(12*N)
                require(raw == start.tobytes(), "initial positions")
                digest.update(raw)
                signs = {}
                for panel in ["O"] + PANELS:
                    for rule in ("O" if panel == "O" else RULES):
                        key = f"{name}/{panel}/{rule}"
                        raw = data.read(48*N)
                        digest.update(raw)
                        votes = unpack(raw)
                        if rule == "U":
                            group = "A" if panel == "C" else panel[0]
                            require(signs.setdefault(group, raw) == raw, key)
                        scalar(j, panel, rule, start, votes, private, selection)
                        totals, curve = recount(start, votes, h, panel, rule, selection)
                        cells[key] = totals
                        for row in curve:
                            require(next(reader) == key.split("/") + list(map(str, row)), (key, row[0]))
                require(not data.read(1), "extra ballots")
            hashes[name] = digest.hexdigest()
            print("Recounted", name, flush=True)
        require(next(reader, None) is None, "extra trajectory rows")
    require(result["sha256"] == hashes, "digests")
    require(result["cells"].keys() == cells.keys(), "cell keys")
    for key, cell in cells.items():
        require(result["cells"][key] == cell, (key, "totals or exposure"))
    decisions(cells, result["claims"], result["decomposition"])
    print("Verified 1671168 paths, 97920 scalar ballots, 24480 trajectory rows and 19 comparisons")


if __name__ == "__main__":
    audit()

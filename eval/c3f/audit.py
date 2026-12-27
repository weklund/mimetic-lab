"""Independent reconstruction from archived positions, phases, samples and ballots."""

import csv
import gzip
import hashlib
import json
from itertools import combinations
from math import isclose, log, sqrt
from pathlib import Path

import numpy as np

# Only the independent C3e trit reader and scalar response arithmetic are shared.
from eval.c3e.audit import response, unpack

HERE = Path(__file__).parent
N = 16384
RULES = "UWRVT"
PANELS = "F0 F2 D0 D2 F3 D3 S FA FB DA DB".split()
SETS = list(combinations(range(11), 4))
FIXED = dict(F0=(1, 4, 6, 9), F2=(1, 2, 8, 9), D0=(3, 6, 8, 11),
             D2=(3, 4, 10, 11), F3=(1, 2, 3, 4), D3=(3, 4, 5, 6))


def require(ok, key):
    if not ok:
        raise ValueError(f"C3f audit failed at {key}")


def generator(j, stream):
    return np.random.default_rng([81153, j, stream])


def slots(panel, t, phase, sample):
    """Zero-based indices of the other people in the queue, oldest first."""
    if panel == "S":
        return SETS[sample]
    if panel in FIXED:
        return tuple(11-i for i in FIXED[panel])
    if panel == "O":
        return ()
    # Delayed blocks see Q in phases 0 and 1, then P in phases 2 and 3.
    pattern = {"FA": "PQPQ", "DA": "PQPQ", "FB": "PPQQ", "DB": "QQPP"}
    template = pattern[panel][(t+phase) % 4]
    indices = (10, 9, 8, 7) if template == "P" else (10, 5, 4, 3)
    return tuple(i-2 for i in indices) if panel.startswith("D") else indices


def schedule_counts(panel, phase, samples):
    """Track individual posting dates and appearances in chronological order."""
    random = panel == "S"
    if random:
        table = np.array(SETS, dtype=np.int16)
        n, weights = len(phase), None
    else:
        n, weights = 4, np.bincount(phase, minlength=4)
    dates = np.zeros((252, n), dtype=np.int16)
    first = np.zeros_like(dates)
    ages = np.zeros(12, dtype=np.int64)
    overlap = np.zeros(5, dtype=np.int64)
    prev = None
    groups = np.arange(n)
    for t in range(240):
        ranks = (table[samples[:, t]] if random else
                 np.array([slots(panel, t, b, 0) for b in range(n)], dtype=np.int16))
        current = t+1+ranks
        if prev is not None:
            count = sum((prev == col[:, None]).any(axis=1).astype(np.int8) for col in current.T)
            overlap += np.bincount(count, weights=weights, minlength=5).astype(np.int64)
        for col in current.T:
            lag = 12+t-col
            ages += np.bincount(lag, weights=weights, minlength=12).astype(np.int64)
            first[col, groups] = np.where(dates[col, groups] == 0, lag, first[col, groups])
            dates[col, groups] += 1
        prev = current

    def frequencies(arr):
        eligible = arr[12:241].ravel()
        w = None if random else np.tile(weights, 229)
        return np.bincount(eligible, weights=w, minlength=12).astype(np.int64).tolist()

    return dict(lags=ages.tolist(), overlap=overlap.tolist(), first=frequencies(first),
                appearances=frequencies(dates))


def scalar(j, panel, rule, start, votes, private, phase, samples):
    """Verify four full paths per cell using explicit queues and scalar weights."""
    draws = generator(j, "OUWRVT".index(rule)+4).uniform(size=(N, 240))
    # Include every rotation phase in the scalar checks.
    for b in range(4):
        i = int(np.flatnonzero(phase == b)[0])
        queue = start[i].tolist()
        h = 1 if private[i, 0] < .5 else -1
        for t in range(240):
            queue.pop(0)
            s = sum(queue[k] for k in slots(panel, t, b, samples[i, t]))
            x = h if private[i, t+1] < 2/3 else -h
            a = 2**((x + response(rule, s*1.75))/2)
            u = draws[i, t]*(a + 1/a + 2)
            vote = 1 if u < a else -1 if u < a + 1/a else 0
            require(vote == votes[i, t], (j, panel, rule, i, t))
            queue.append(vote)


def recount(start, votes, h):
    """Reconstruct the roster by actor ID and count supporters on each side."""
    roster = start.T.copy()
    n = len(h)
    target = np.zeros(n, dtype=np.int8)
    time = np.full(n, 241, dtype=np.int16)
    streak = np.zeros(n, dtype=np.int16)
    held = np.zeros(n, dtype=bool)
    curve = []
    for t, vote in enumerate(votes.T):
        roster[t % 12] = vote
        now = (roster == 1).all(axis=0) | (roster == -1).all(axis=0)
        new = now & (target == 0)
        target[new] = vote[new]
        time[new] = t+1
        streak = (streak+1)*now
        held |= streak == 13
        curve.append((t+1, int(now.sum()), int(np.count_nonzero(target))))
    return dict(alex=int((target == 1).sum()), casey=int((target == -1).sum()),
                aligned=int((target == h).sum()), hit=int(np.count_nonzero(target)),
                terminal=int(now.sum()), by12=int((time <= 12).sum()),
                time=int(time.sum()), sustained=int(held.sum())), curve


def survival():
    values = {}
    for r in "O"+RULES:
        f = response(r, 7)
        for aligned in (0, 1):
            h = 1 if aligned else -1
            # The probability of Alex equals the square of a logistic probability.
            a = (1 + 2**(-(f+h)/2))**-2
            b = (1 + 2**(-(f-h)/2))**-2
            values[f"{r}/{aligned}"] = round(((2*a+b)/3)**12, 12)
    return values

def audit_score(result):
    """Fixed interval widths permit independent scoring from integer totals."""
    cells = result["cells"]

    def means(setting="primary", rules=RULES, metric="hit"):
        return {p: sum(cells[f"{setting}/{p}/{r}"][metric] for r in rules)/(N*len(rules))
                for p in PANELS}

    def grid(v, low="0", high="2"):
        speed = ((v["F"+low]+v["F"+high]) - (v["D"+low]+v["D"+high]))/2
        overlap = ((v["F"+high]+v["D"+high]) - (v["F"+low]+v["D"+low]))/2
        a = v["F"+high]-v["F"+low]
        b = v["D"+high]-v["D"+low]
        return dict(speed=speed, overlap=overlap, interaction=a-b, advantage=speed-abs(overlap),
                    speed_low=v["F"+low]-v["D"+low], speed_high=v["F"+high]-v["D"+high],
                    overlap_fast=a, overlap_delayed=b)

    def near(x, y):
        if isinstance(x, dict):
            return x.keys() == y.keys() and all(near(x[k], y[k]) for k in x)
        if isinstance(x, list):
            return len(x) == len(y) and all(near(a, b) for a, b in zip(x, y))
        if isinstance(x, float):
            return isclose(x, y, rel_tol=0, abs_tol=1e-12)
        return x == y

    facts = {}
    for setting in ("primary", "split"):
        v = means(setting)
        facts[setting] = dict(fixed=grid(v), rotating=grid(v, "A", "B"),
                              newest_gap=v["F3"]-v["S"], window_speed=v["F3"]-v["D3"],
                              residual=v["D3"]-v["S"])
    require(near(facts, result["factorial"]), "simple effects")
    require(near(survival(), result["conditional_survival"]), "survival formula")

    def diagonals(v):
        return [v["speed"]+v["overlap"], v["speed"]-v["overlap"]]

    main = facts["primary"]
    f, r = main["fixed"], main["rotating"]
    tests = [
        (.08, [main["newest_gap"]]), (.05, [f["speed"]]), (.05, [f["overlap"]]),
        (.05, diagonals(f)), (-.10, [f["interaction"]]), (.05, [main["window_speed"]]),
        (-.05, [main["residual"]]), (.05, [r["speed"]]), (.05, [r["overlap"]]),
        (.05, diagonals(facts["split"]["fixed"])), (.10, [grid(means(rules="R"))["speed"]]),
        (12, [-grid(means(metric="time"))["speed"]]),
        (.05, [grid(means(metric="sustained"))["speed"]])]
    expected = {}
    for k, (mark, estimates) in enumerate(tests, 153):
        radius = sqrt(log(2*15/.05)*{157: 4, 164: 480}.get(k, 2)**2/(2*N))
        parts = []
        for estimate in estimates:
            left, right = estimate-radius, estimate+radius
            if mark < 0:
                status = ("refuted" if left > -mark or right < mark else
                          "reproduced" if left >= mark and right <= -mark else "stated")
            else:
                status = "refuted" if right < mark else "reproduced" if left >= mark else "stated"
            parts.append(dict(estimate=estimate, lower=left, upper=right, status=status))
        state = min((x["status"] for x in parts), key=("refuted", "stated", "reproduced").index)
        expected[f"L{k}"] = dict(parts=parts, status=state, minimum=mark,
                                 maximum=-mark if mark < 0 else None)
    require(near(expected, result["claims"]), "claims")


def audit(folder=HERE):
    result = json.loads((folder/"results.json").read_text())
    require(result["groups_per_cell"] == N and result["updates"] == 240, "size")
    hashes, cells, schedules = {}, {}, {}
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
                keys = generator(j, 1).uniform(size=(N, 12))
                start = np.array([1]*5 + [-1]*5 + [0, 0], dtype=np.int8)[np.argsort(keys, kind="stable")]
            selection = generator(j, 2).integers(330, size=(N, 240), dtype="i4")
            phases = generator(j, 3).integers(4, size=N, dtype="i4")
            with gzip.open(folder/f"{name}.bin.gz") as data:
                raw = data.read(N*(12+1+480))
                digest.update(raw)
                require(raw[:12*N] == start.tobytes(), "opening")
                phase = np.frombuffer(raw[12*N:13*N], dtype="u1")
                samples = np.frombuffer(raw[13*N:], dtype="<u2").reshape(N, 240)
                require(np.array_equal(samples, selection), "sample draws")
                require(np.array_equal(phase, phases), "phases")
                for panel in ["O"] + PANELS:
                    if panel != "O":
                        schedules[f"{name}/{panel}"] = schedule_counts(panel, phase, samples)
                    for rule in ("O" if panel == "O" else RULES):
                        key = f"{name}/{panel}/{rule}"
                        raw = data.read(N*48)
                        digest.update(raw)
                        votes = unpack(raw, N)
                        scalar(j, panel, rule, start, votes, private, phase, samples)
                        cells[key], curve = recount(start, votes, h)
                        for row in curve:
                            require(next(reader) == key.split("/") + list(map(str, row)), (key, row[0]))
                require(not data.read(1), "extra ballots")
            hashes[name] = digest.hexdigest()
            print("Recounted", name, flush=True)
        require(next(reader, None) is None, "extra trajectory rows")
    require(result["sha256"] == hashes, "digests")
    require(result["schedules"] == schedules, "schedule diagnostics")
    require(result["cells"] == cells, "cell totals")
    audit_score(result)
    print("Verified 1835008 paths, 107520 scalar ballots, 26880 trajectory rows and 15 intervals")


if __name__ == "__main__":
    audit()

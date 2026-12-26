"""Independent C3d audit. No imports from the generator or scorer."""

import csv
import gzip
import hashlib
import json
from math import isclose, log, sqrt
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
N = 8192
RULES = "UWRVT"
CELLS = ["none/O"] + [m + "/" + r for m in ("rolling", "fading", "full") for r in RULES]


def require(condition, key):
    if not condition:
        raise ValueError(f"C3d audit failed at {key}")


def magnitude(rule, d):
    q = abs(d)
    return {"O": 0, "U": int(q > 0), "W": sqrt(q), "R": q,
            "V": q*q, "T": int(q >= 3)}[rule]


def uniforms(setting, stream, cols):
    return np.random.default_rng([79130, setting, stream]).uniform(size=(N, cols))


def audit_choices(rows, setting, arm, private, start):
    """Rebuild selected groups with an explicit visit queue and scalar weights."""
    require(np.array_equal(rows[:, :12], start), "opening")
    name = CELLS[arm]
    memory, rule = name.split("/")
    last = 11 if setting == 2 else 4
    norm = sum(magnitude(rule, k)**2 for k in range(1, last+1)) / last
    draws = uniforms(setting, arm+2, 240)
    for index in (0, 1, N//2, N-1):
        queue = start[index].tolist()
        h = 1 if private[index, 0] < .5 else -1
        for t in range(240):
            queue.pop(0)
            if memory == "fading":
                d = sum(v * .8**j for j, v in enumerate(reversed(queue)))
            elif memory == "rolling":
                d = sum(queue[-4:])
            else:
                d = sum(queue)
            x = h if private[index, t+1] < 2/3 else -h
            shift = 2*magnitude(rule, d)/sqrt(norm) if norm else 0
            a = 2**((x + (shift if d > 0 else -shift))/2)
            z = draws[index, t] * (a + 1/a + 2)
            vote = 1 if z < a else -1 if z < a + 1/a else 0
            require(vote == rows[index, t+12], (setting, name, index, t))
            queue.append(vote)


def recount(rows, split):
    """Online state machine. Update one person, then count their entire roster."""
    n = len(rows)
    state = rows[:, :12].copy()
    named = state.copy()
    changed = np.zeros(n, bool)
    first4, first8, winner = np.zeros((3, n), np.int8)
    t4, t8a, t8c, hit_time = np.full((4, n), 241, np.int16)
    failed, sustained, broke = np.zeros((3, n), bool)
    streak = np.zeros(n, np.int16)
    curve = []
    for t, vote in enumerate(rows[:, 12:].T, 1):
        i = (t-1) % 12
        changed |= vote * named[:, i] == -1
        named[:, i] = np.where(vote == 0, named[:, i], vote)
        state[:, i] = vote
        a = np.count_nonzero(state == 1, axis=1)
        c = np.count_nonzero(state == -1, axis=1)
        if not split:
            four = (first4 == 0) & (np.maximum(a, c) == 4)
            t4[four] = t
            first4[four] = np.where(a[four] == 4, 1, -1)
        t8a[(a == 8) & (t8a == 241)] = t
        t8c[(c == 8) & (t8c == 241)] = t
        first8[(first8 == 0) & (a == 8)] = 1
        first8[(first8 == 0) & (c == 8)] = -1
        united = (a == 12) | (c == 12)
        new = (winner == 0) & united
        hit_time[new] = t
        winner[new] = np.where(a[new] == 12, 1, -1)
        failed |= (winner == 0) & (((first8 == 1) & (a <= 6)) |
                                   ((first8 == -1) & (c <= 6)))
        streak = (streak + 1) * united
        sustained |= streak == 13
        broke |= (hit_time < t) & (t <= hit_time + 12) & ~united
        curve.append((t, int(a.sum()), int(c.sum()), int(united.sum()),
                      int(np.count_nonzero(winner))))
        if t == 12:
            frozen = united.copy()

    hit = winner != 0
    eligible = hit_time <= 228
    out = dict(alex=winner == 1, casey=winner == -1, time=hit_time, hit=hit,
               by12=hit_time <= 12, frozen=frozen, terminal=united, sustained=sustained,
               first_broke=broke & eligible, eligible=eligible, reached8=first8 != 0,
               failed=failed, recovered=failed & hit, changed=changed,
               returned=failed & (first8 == winner), redirected=failed & (first8 == -winner),
               unresolved=failed & ~hit)
    if not split:
        finished = hit & (winner == first4)
        midpoint = np.where(winner == 1, t8a, t8c)
        out.update(finished=finished, accelerated=finished & (2*midpoint > t4 + hit_time))
    return {k: int(v.sum()) for k, v in out.items()}, curve


def decisions(totals, claims):
    # Bounds depend only on the range, so integer event totals suffice.
    def rate(event="hit", memory="full", setting="primary", rules=RULES):
        return sum(totals[f"{setting}/{memory}/{r}"][event] for r in rules) / (N*len(rules))

    estimates = [
        rate() - rate(memory="rolling"), rate() - rate(memory="fading"),
        rate("terminal") - rate("frozen"), rate("time", rules="R") - rate("time", rules="V"),
        rate("sustained", rules="V") - rate("sustained", rules="R"),
        rate("accelerated", rules="V") - rate("accelerated", rules="R"),
        rate("sustained", rules="R") - rate("sustained", "none", rules="O"),
        rate(setting="split") - rate(memory="rolling", setting="split"),
        rate(setting="wide") - rate(memory="rolling", setting="wide"), rate("recovered")]
    marks = [.1, .05, .1, 12, .1, .05, .05, .1, .05, .05]
    require(set(claims) == {f"L{i}" for i in range(131, 141)}, "claim set")
    for i, (v, mark) in enumerate(zip(estimates, marks, strict=True), 131):
        row = claims[f"L{i}"]
        span = {134: 480, 140: 1}.get(i, 2)
        margin = sqrt(log(2*10/.05) * span**2 / (2*N))
        expected = dict(estimate=v, lower=v-margin, upper=v+margin, minimum=mark)
        require(all(isclose(row[k], x, rel_tol=0, abs_tol=1e-12)
                    for k, x in expected.items()), i)
        status = "refuted" if v+margin < mark else "reproduced" if v-margin >= mark else "stated"
        require(row["status"] == status, i)


def audit(folder=HERE):
    result = json.loads((folder/"results.json").read_text())
    require(result["groups_per_cell"] == N and result["updates"] == 240, "size")
    totals, digest = {}, hashlib.sha256()
    with gzip.open(folder/"positions.bin.gz") as data, (folder/"trajectories.csv").open() as f:
        reader = csv.reader(f)
        require(next(reader) == "setting memory rule update alex_positions casey_positions unanimous ever".split(), "columns")
        for j, name in enumerate(("primary", "split", "wide")):
            private = uniforms(j, 0, 241)
            start = np.tile([0]*11 + [1], (N, 1))
            if j == 1:
                keys = uniforms(j, 1, 12)
                start = np.array([1]*5 + [-1]*5 + [0, 0])[np.argsort(keys, kind="stable")]
            for arm, cell in enumerate(CELLS):
                key = f"{name}/{cell}"
                raw = data.read(N*252)
                digest.update(raw)
                rows = np.frombuffer(raw, dtype="i1").reshape(N, 252)
                require(rows.min() >= -1 and rows.max() <= 1, key)
                audit_choices(rows, j, arm, private, start)
                totals[key], curve = recount(rows, j == 1)
                for row in curve:
                    require(next(reader) == key.split("/") + list(map(str, row)), (key, row[0]))
            print("Recounted", name, flush=True)
        require(not data.read(1) and next(reader, None) is None, "extra data")
    require(digest.hexdigest() == result["sha256"], "digest")
    require(totals == result["totals"], "cell summaries")
    decisions(totals, result["claims"])
    print("Verified 393216 paths, 46080 scalar decisions, 11520 trajectory rows and ten verdicts")


if __name__ == "__main__":
    audit()

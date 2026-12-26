"""Reconstruct E3b eligibility, four endpoints and paired contrasts from ballots."""

from collections import Counter
from math import comb

from eval.e2.model import NONE
from eval.e3.score import check, verdict
from .model import ARMS, BRANCHES, ENTRY, FOLLOW, N, keys, start

MARGINS = {"L21": 5, "L22": 5, "L23": 10, "L24": 5}
EARLY = 5
GROUPS = ("miss", "exact", "abstention", "accusation")


def leader(votes):
    counts = Counter(votes)
    counts.pop(NONE, None)
    return counts.most_common(1)[0] if counts else (None, 0)


def entry(history):
    if not 1 <= len(history) <= ENTRY:
        raise ValueError("wrong entry length")
    for t, votes in enumerate(history, 1):
        check(votes, N, set())
        v, count = leader(votes)
        if count < 38:
            continue
        if t != len(history):
            raise ValueError("continued past first trigger")
        if count == 39:
            return "exact", v, None, None
        h, = [i for i, x in enumerate(votes) if i != v and x != v]
        if votes[h] == NONE:
            return "abstention", v, h, None
        return "accusation", v, h, votes[h]
    if len(history) != ENTRY:
        raise ValueError("early stop without trigger")
    return "miss", None, None, None


def observe(path, name, v, h, w):
    gone = {v} if name.startswith("remove_") else set()
    possible = N - len(gone) - 1
    expected = [NONE] * N
    if name.endswith("_keep"):
        expected[h] = w
    if len(path) != FOLLOW + 1 or path[0] != expected:
        raise ValueError("invalid intervention or horizon")
    check(path[0], N, gone)
    pairs, mutual, targets = set(), set(), set()
    original = tuple(sorted((h, w)))
    crossing = focus = hit = unanimous = None
    for t, votes in enumerate(path[1:], 1):
        check(votes, N, gone)
        if t <= EARLY:
            for i, j in enumerate(votes):
                if j == NONE:
                    continue
                targets.add(j)
                pair = (i, j) if i < j else (j, i)
                if pair != original:
                    pairs.add(pair)
                    if votes[j] == i:
                        mutual.add(pair)
        target, count = leader(votes)
        if crossing is None and 5 * count > 4 * possible:
            crossing, focus = t, target
        if hit is None and count == possible:
            hit, unanimous = t, target
    return dict(pairs=len(pairs), reciprocal=len(mutual), targets=len(targets),
                wait=FOLLOW if crossing is None else crossing - 1,
                crossing=crossing, focus=focus, hit=hit, unanimous=unanimous,
                crossed=int(crossing is not None), on_w=int(focus == w),
                exact=int(hit is not None))


def effects(row):
    delay = row["remove_erase_wait"] - row["remove_keep_wait"]
    control = row["clear_erase_wait"] - row["clear_keep_wait"]
    return dict(L21=row["remove_keep_pairs"] - row["remove_erase_pairs"],
                L22=delay, L23=row["remove_keep_exact"] - row["remove_erase_exact"],
                L24=delay - control)


def measure(record):
    n, seed, arm = key = record["n"], record["seed"], record["arm"]
    inputs = start(*key)[0]
    if any(record[k] != val for k, val in inputs.items()):
        raise ValueError("inputs differ from registration")
    history, paths = record["targets"], record["paths"]
    kind, v, h, w = entry(history)
    row = dict(n=n, seed=seed, arm=arm, entry=kind, victim=v, holdout=h, other=w,
               trigger=None if v is None else len(history))
    if kind != "accusation":
        if paths is not None:
            raise ValueError("ineligible entry cannot have branches")
        return row
    if not paths or set(paths) != set(BRANCHES):
        raise ValueError("missing or unexpected branch")
    for name in BRANCHES:
        metrics = observe(paths[name], name, v, h, w)
        row.update({name + "_" + k: val for k, val in metrics.items()})
    row.update(effects(row))
    return row


def compare(claim, values):
    m = len(values)
    wins = sum(x > 0 for x in values)
    losses = sum(x < 0 for x in values)
    d = wins + losses
    num = sum(comb(d, j) for j in range(wins, d + 1))
    den = 1 << d
    total = sum(values) * (100 if claim == "L23" else 1)
    passed = total >= MARGINS[claim] * m and 280 * num <= den
    return dict(claim=claim, pairs=m, wins=wins, ties=m-d, losses=losses,
                mean=total/m if m else None, margin=MARGINS[claim],
                p=num/den, passed=passed if m >= 40 else None)


def summarize(records):
    rows, cells, checks = [], [], []
    for key, r in zip(keys(), records, strict=True):
        if key != (r["n"], r["seed"], r["arm"]):
            raise ValueError("wrong trial key or order")
        rows.append(measure(r))
    for arm, rules in ARMS.items():
        starts = [r for r in rows if r["arm"] == arm]
        counts = Counter(r["entry"] for r in starts)
        group = [r for r in starts if r["entry"] == "accusation"]
        totals = {name: {k: sum(r[name+"_"+k] for r in group)
                         for k in ("pairs", "reciprocal", "targets", "wait",
                                   "crossed", "on_w", "exact")} for name in BRANCHES}
        cells.append(dict(arm=arm, coverage={k: counts[k] for k in GROUPS},
                          totals=totals, interaction_sum=sum(r["L24"] for r in group)))
        for claim in MARGINS:
            if claim == "L24" and rules.gamma != 1:
                continue  # Squared interactions are descriptive only.
            checks.append(dict(arm=arm, **compare(claim, [r[claim] for r in group])))
    results = dict(trials=len(rows), eligible=sum(c["coverage"]["accusation"] for c in cells),
                   cells=cells, checks=checks,
                   verdicts={k: verdict([c for c in checks if c["claim"] == k]) for k in MARGINS})
    columns = dict.fromkeys(k for row in rows for k in row)
    return results, [columns | row for row in rows]

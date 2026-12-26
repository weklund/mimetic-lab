"""Score E3 from archived ballots. Keep each registered comparison within a trigger."""

from collections import Counter
from itertools import combinations, product
from math import comb

from eval.e2.model import NONE, trigger
from .model import (ACTIVE, ARMS, COOLDOWN, DELETIONS, ENTRY, FOLLOW, PASSIVE,
                    SEEDS, SIZES, clear, control_draws, keys, start)

MARGINS = {"L18": 5, "L19": 1, "L20": 5}
LATE = FOLLOW // 2


def check(votes, n, gone):
    if len(votes) != n or any(
        type(v) is not int or v == i or not NONE <= v < n or v in gone
        or (i in gone and v != NONE) for i, v in enumerate(votes)
    ):
        raise ValueError("illegal ballot")


def pairs(votes):
    return {(i, v) if i < v else (v, i) for i, v in enumerate(votes) if v != NONE}


def crisis(votes, living):
    counts = Counter(votes)
    counts.pop(NONE, None)
    return 5 * max(counts.values(), default=0) > 4 * (living - 1)


def observe(path, n, gone):
    """Index zero is the intervention snapshot, never an update."""
    if len(path) != FOLLOW + 1:
        raise ValueError("wrong follow-up length")
    wait = FOLLOW
    late = 0
    seen = set()
    for t, votes in enumerate(path):
        check(votes, n, gone)
        if t == 0:
            continue
        if wait == FOLLOW and crisis(votes, n - len(gone)):
            wait = t - 1
        current = pairs(votes)
        seen.update(current)
        if t > LATE:
            late += len(current)
    at_risk = set(combinations(sorted(set(range(n)) - gone), 2)) - pairs(path[0])
    return wait, late, at_risk, seen & at_risk


def policy_events(n, victim, ballots, selected):
    if len(ballots) != FOLLOW:
        raise ValueError("wrong policy length")
    gone = {victim}
    events = [[0, victim]]
    for t, votes in enumerate(ballots, 1):
        check(votes, n, gone)
        if len(gone) == 1 and votes != selected[t]:
            raise ValueError("policy diverged before second intervention")
        if t - events[-1][0] >= COOLDOWN:
            v = trigger([x for i, x in enumerate(votes) if i not in gone])
            if v is not None:
                gone.add(v)
                events.append([t, v])
    return events


def effects(row):
    return dict(L18=row["selected_wait"] - row["random_wait"],
                L19=(row["random_late"] - row["selected_late"]
                     - row["passive_random_late"] + row["passive_selected_late"]),
                L20=row["selected_wait"] - row["clear_wait"])


def measure(record):
    n, seed, arm = key = record["n"], record["seed"], record["arm"]
    inputs = start(*key)[0]
    if any(record[k] != v for k, v in inputs.items()):
        raise ValueError("inputs differ from registration")
    history, branch = record["targets"], record["followup"]
    if not 1 <= len(history) <= ENTRY:
        raise ValueError("wrong entry length")
    past = set()
    for t, votes in enumerate(history, 1):
        check(votes, n, set())
        past.update(pairs(votes))
        victim = trigger(votes)
        if victim is not None and t != len(history):
            raise ValueError("continued past first trigger")
    row = dict(n=n, seed=seed, arm=arm, trigger=None, victim=victim)
    if victim is None:
        if branch is not None or len(history) != ENTRY:
            raise ValueError("miss must complete entry without branches")
        return row
    paths, other = branch["paths"], branch["random_id"]
    if set(paths) != set(ACTIVE + PASSIVE) or other != control_draws(n, seed)[0]:
        raise ValueError("wrong branches or control draw")
    pre = history[-1]
    h = n - 1 - pre.count(victim)
    row.update(trigger=len(history), exact=int(h == 0), random_id=other,
               same=int(other == victim), pre_votes=n - pre.count(NONE),
               pre_pairs=len(pairs(pre)))
    risks, changes = {}, {}
    for name in ACTIVE:
        who = {"selected": victim, "random": other, "clear": victim}.get(name)
        gone = {who} if name in DELETIONS else set()
        path = paths[name]
        if not path or path[0] != (pre if who is None else clear(pre, who)):
            raise ValueError("incorrect immediate state")
        wait, late, risk, new = observe(path, n, gone)
        risks[name], changes[name] = risk, new
        row.update({name + "_votes": n - path[0].count(NONE),
                    name + "_pairs": len(pairs(path[0])), name + "_wait": wait,
                    name + "_quiet": int(wait == FOLLOW), name + "_late": late,
                    name + "_risk": len(risk), name + "_first": len(new - past),
                    name + "_renewed": len(new & past)})
        if name in DELETIONS:
            passive = paths["passive_" + name]
            if (not passive or passive[0] != path[0]
                    or any(b not in (a, NONE) for x, y in zip(passive, passive[1:])
                           for a, b in zip(x, y))):
                raise ValueError("passive branch can only lose votes")
            row["passive_" + name + "_late"] = observe(passive, n, gone)[1]
    if row["selected_votes"] > h or (other != victim and
            paths["random"][0].count(victim) < n - 2 - h):
        raise ValueError("L5 bound violated")
    common = risks["selected"] & risks["random"]
    row["common_risk"] = len(common)
    for name in DELETIONS:
        changed = changes[name] & common
        row[name + "_common_first"] = len(changed - past)
        row[name + "_common_renewed"] = len(changed & past)
    events = policy_events(n, victim, branch["policy"], paths["selected"])
    if events != branch["events"]:
        raise ValueError("wrong removal log")
    row.update(removed=len(events), fraction=len(events)/n,
               intervals=" ".join(str(b[0] - a[0]) for a, b in zip(events, events[1:])))
    row.update(effects(row))
    return row


def compare(claim, values):
    scale = LATE if claim == "L19" else 1
    m = len(values)
    wins = sum(x > 0 for x in values)
    losses = sum(x < 0 for x in values)
    k = wins + losses
    num = sum(comb(k, j) for j in range(wins, k + 1))
    den = 2 ** k
    total = sum(values)
    passed = total >= MARGINS[claim] * scale * m and 480 * num <= den
    return dict(claim=claim, pairs=m, wins=wins, ties=m-k, losses=losses,
                mean=total/(scale*m) if m else None, margin=MARGINS[claim],
                p=num/den, passed=passed if m >= 40 else None)


def verdict(tests):
    if any(c["passed"] is None for c in tests):
        return "stated"
    return "reproduced" if all(c["passed"] for c in tests) else "refuted"


def summarize(records):
    rows, cells, checks = [], [], []
    for key, record in zip(keys(), records, strict=True):
        if key != (record["n"], record["seed"], record["arm"]):
            raise ValueError("wrong trial key or order")
        rows.append(measure(record))
    for n, arm in product(SIZES, ARMS):
        hits = [r for r in rows if (r["n"], r["arm"]) == (n, arm) and r["trigger"]]
        intervals = Counter(int(s) for r in hits for s in r["intervals"].split())
        totals = {k: sum(r[k] for r in hits) for k in (hits[0] if hits else ())
                  if k not in {"n", "arm", "seed", "trigger", "victim", "random_id",
                               "intervals", "fraction"}}
        cells.append(dict(n=n, arm=arm, triggers=len(hits), misses=len(SEEDS)-len(hits),
                          totals=totals, intervals={str(k): intervals[k] for k in sorted(intervals)}))
        for claim in MARGINS:
            checks.append(dict(n=n, arm=arm, **compare(claim, [r[claim] for r in hits])))
    results = dict(trials=len(rows), triggers=sum(c["triggers"] for c in cells),
                   cells=cells, checks=checks,
                   verdicts={k: verdict([t for t in checks if t["claim"] == k]) for k in MARGINS})
    # The first start may miss. Use one column order and leave missing endpoints blank.
    columns = dict.fromkeys(k for row in rows for k in row)
    return results, [columns | row for row in rows]

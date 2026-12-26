"""Reconstruct E3g outcomes, onset diagnostics and 30 paired decisions."""

from collections import Counter
from itertools import product
from math import comb

from eval.e2.model import NONE, State
from eval.e3.model import FOLLOW, control_draws, remove
from eval.e3.score import check
from eval.e3b.score import GROUPS, entry, leader
from eval.e3e.model import owners
from eval.e3e.score import verdict
from .model import (ACTIVATION, ASSIGNMENTS, CONTEXTS, MECHANISMS, N, ONSET,
                    WINDOWS, keys, select, start)

MARGINS = {f"L{k}": 10 if k < 55 else 5 if k < 59 else 2 for k in range(51, 66)}
BINS = ("1-5", "6-10", "11-100", "unobserved")


def observe(ballots, initial, v):
    if not 2 <= len(ballots) <= FOLLOW+1 or ballots[0] != initial:
        raise ValueError("wrong first ballot or horizon")
    for t, votes in enumerate(ballots):
        check(votes, N, {v})
        j, count = leader(votes)
        if t and count == N-2:
            if t+1 != len(ballots):
                raise ValueError("continued past exact agreement")
            return j, t
    if len(ballots) != FOLLOW+1:
        raise ValueError("early stop without agreement")
    return None, None


def validate_diag(diag, ballots, i, mechanism):
    if set(diag) != set(ONSET+ACTIVATION):
        raise ValueError("incorrect diagnostics")
    for t in diag.values():
        if t is not None and (type(t) is not int or not 1 <= t < len(ballots)):
            raise ValueError("invalid onset")
    if diag["proposal"] and (not diag["eligible"] or diag["proposal"] < diag["eligible"]):
        raise ValueError("proposal before eligibility")
    if diag["ballot"] != next((t for t, votes in enumerate(ballots) if i in votes), None):
        raise ValueError("incorrect first ballot against holder")
    for k, rule in zip(ACTIVATION, "ORDD", strict=True):
        if diag[k] and mechanism != rule:
            raise ValueError("wrong activation")
    if diag["blocked"] and (not diag["feedback"] or diag["blocked"] <= diag["feedback"]):
        raise ValueError("lock before feedback")


def contrasts(row, context):
    result = {}
    for k, rule in enumerate(MECHANISMS):
        holding = full = timing = 0
        for a in ASSIGNMENTS:
            i, j = owners(row, a)
            prefix = f"{context}_{a}_{rule}_"
            base = row[prefix+"base_target"]
            holding += int(base == i) - int(base == j)
            full += int(base == i) - int(row[prefix+"full_target"] == i)
            timing += int(row[prefix+"early_target"] == i) - int(row[prefix+"late_target"] == i)
        result[f"L{51+k}"] = holding / 2
        result[f"L{55+k}"] = full / 2
        result[f"L{59+k}"] = timing / 2
    result["L63"] = result["L51"] - result["L52"]
    result["L64"] = result["L53"] - result["L51"]
    result["L65"] = result["L54"] - result["L51"]
    return result


def measure(record):
    n, seed, arm = record["n"], record["seed"], record["arm"]
    inputs, world, _, _ = start(n, seed, arm)
    if any(record[k] != val for k, val in inputs.items()):
        raise ValueError("unregistered inputs")
    history, fork = record["targets"], record["fork"]
    kind, v, h, w = entry(history)
    row = dict(n=n, seed=seed, arm=arm, entry=kind, trigger=len(history) if v is not None else None,
               removed=v, accuser=h, original=w)
    if kind != "accusation":
        if fork is not None:
            raise ValueError("unexpected fork")
        return row
    if not fork:
        raise ValueError("missing fork")
    state = State(**fork["trigger"])
    if state.targets != history[-1]:
        raise ValueError("wrong trigger ballot")
    _, repairs = control_draws(n, seed)
    live, post = remove(world, state, v, repairs[0])
    if (live._asdict(), post._asdict()) != (fork["world"], fork["state"]):
        raise ValueError("incorrect repair")
    plan = select(live, post, v, h, w, seed)
    if fork["plan"] != plan:
        raise ValueError("incorrect plan")
    row["selection"] = plan["reason"]
    paths, diagnostics = fork["paths"], fork["diagnostics"]
    source = fork["source"]
    if len(source) != N or any(type(r) is not int or r == k or not NONE <= r < N
                               for k, r in enumerate(source)):
        raise ValueError("invalid desire source")
    if row["selection"] != "usable":
        if paths is not None or diagnostics is not None:
            raise ValueError("unexpected paths")
        return row
    prefixes = {"_".join(k) for k in product(CONTEXTS, ASSIGNMENTS, MECHANISMS)}
    if not diagnostics or set(diagnostics) != prefixes:
        raise ValueError("incorrect diagnostic keys")
    if not paths or set(paths) != {p+"_"+name for p in prefixes for name in WINDOWS}:
        raise ValueError("incorrect branches")
    row.update({k: plan[k] for k in ("a", "b", "c", "x", "y")})
    row.update(demand=len(plan["seekers"]), paths=len(paths), updates=0)
    for context in CONTEXTS:
        initial = post.targets if context == "keep" else [NONE]*n
        for a, rule in product(ASSIGNMENTS, MECHANISMS):
            prefix = f"{context}_{a}_{rule}"
            base = paths[prefix+"_base"]
            i, _ = owners(plan, a)
            validate_diag(diagnostics[prefix], base, i, rule)
            for name, t in diagnostics[prefix].items():
                row[prefix+"_"+name] = t
            for variant in WINDOWS:
                key = prefix+"_"+variant
                branch = paths[key]
                row[key+"_target"], row[key+"_hit"] = observe(branch, initial, v)
                row["updates"] += len(branch)-1
                if variant in ("late", "next") and branch[:6] != base[:6]:
                    raise ValueError("diverged before pause")
            if paths[prefix+"_early"][:6] != paths[prefix+"_full"][:6]:
                raise ValueError("different early pauses")
            if paths[prefix+"_next"][:11] != paths[prefix+"_late"][:11]:
                raise ValueError("different delayed pauses")
        row.update({context+"_"+k: value for k, value in contrasts(row, context).items()})
    return row


def decision(claim, context, values):
    m = len(values)
    wins, losses = sum(x > 0 for x in values), sum(x < 0 for x in values)
    n = wins + losses
    tail = sum(comb(n, k) for k in range(wins, n+1))
    # Every contrast is an integer number of half units, including L63 to L65.
    total = sum(int(2*x) for x in values)
    margin = MARGINS[claim]
    passed = 100*total >= 2*m*margin and 600*tail <= 2**n
    return dict(claim=claim, context=context, observations=m, wins=wins, ties=m-n,
                losses=losses, effect=100*total/(2*m) if m else None,
                margin=margin, p=tail/2**n, passed=passed if m >= 40 else None)


def bucket(t):
    if t is None:
        return BINS[-1]
    return BINS[0 if t <= 5 else 1 if t <= 10 else 2]


def events(rows, context, rule):
    outcomes = {v: Counter() for v in WINDOWS}
    onset = {k: Counter() for k in ONSET}
    activation = Counter()
    for row in rows:
        for a in ASSIGNMENTS:
            i, j = owners(row, a)
            key = f"{context}_{a}_{rule}_"
            for v in WINDOWS:
                target = row[key+v+"_target"]
                category = {i: "i", j: "j", None: "miss"}.get(target, "other")
                outcomes[v][category] += 1
            for k in ONSET:
                onset[k][bucket(row[key+k])] += 1
            for k in ACTIVATION:
                activation[k] += row[key+k] is not None
    return dict(assignments=2*len(rows), activation=dict(activation),
                onset={k: {b: dist[b] for b in BINS} for k, dist in onset.items()},
                targets={v: {k: dist[k] for k in ("i", "j", "other", "miss")}
                         for v, dist in outcomes.items()})


def summarize(records):
    rows = []
    for key, record in zip(keys(), records, strict=True):
        if key != (record["n"], record["seed"], record["arm"]):
            raise ValueError("wrong key or order")
        rows.append(measure(record))
    usable = [r for r in rows if r.get("selection") == "usable"]
    coverage = Counter(r["entry"] for r in rows)
    selection = Counter(r.get("selection") for r in rows)
    checks, verdicts = [], {}
    for claim in MARGINS:
        pair = [decision(claim, c, [r[c+"_"+claim] for r in usable]) for c in CONTEXTS]
        checks.extend(pair)
        verdicts[claim] = verdict(pair)
    results = dict(trials=len(rows), coverage={k: coverage[k] for k in GROUPS},
                   selection={k: selection[k] for k in ("no_X", "no_Y", "no_c", "usable")},
                   paths=sum(r["paths"] for r in usable), updates=sum(r["updates"] for r in usable),
                   events={c: {g: events(usable, c, g) for g in MECHANISMS} for c in CONTEXTS},
                   checks=checks, verdicts=verdicts)
    columns = dict.fromkeys(k for row in rows for k in row)
    return results, [columns | row for row in rows]

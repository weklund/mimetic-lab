"""Reconstruct the registered E3f tests and early rivalry opportunities."""

from collections import Counter
from itertools import product
from math import comb

from eval.e2.model import NONE, State, advance, prestige
from eval.e3.model import FOLLOW, control_draws, remove
from eval.e3.score import check
from eval.e3b.score import GROUPS, entry, leader
from eval.e3e.model import owners
from eval.e3e.score import verdict
from .model import (ASSIGNMENTS, CONTEXTS, GATES, N, RULES, VARIANTS, WINDOW,
                    keys, select, setup, start)

MARGINS = {"L43": 10, "L44": 10, "L45": 10, "L46": 5, "L47": 5, "L48": 5,
           "L49": 2, "L50": 2}


def observe(ballots, initial, v):
    if not WINDOW + 1 <= len(ballots) <= FOLLOW + 1 or ballots[0] != initial:
        raise ValueError("wrong first ballot or horizon")
    hit = target = None
    for t, votes in enumerate(ballots):
        check(votes, N, {v})
        if t and hit is None:
            j, count = leader(votes)
            if count == N - 2:
                hit, target = t, j
    if len(ballots) != 1 + max(WINDOW, hit or FOLLOW):
        raise ValueError("wrong stopping time")
    return target, hit


def opportunities(live, post, plan, draws, paths):
    """One common old-state desire and prestige stream, two ownership mappings."""
    worlds = {a: setup(live, post, plan, a, "keep", "base")[0] for a in ASSIGNMENTS}
    state = post
    counts = Counter()
    for t, d in enumerate(draws, 1):
        ranks = prestige(live, state.models)
        for a, world in worlds.items():
            for seeker, obj in enumerate(state.desires):
                if obj == NONE:
                    continue
                holder = world.holders[obj]
                if holder in (NONE, seeker) or abs(ranks[seeker] - ranks[holder]) > RULES.tau:
                    continue
                shared = state.desires[holder] == obj
                linked = shared and state.models[seeker] == holder
                for gate in GATES[:1 + int(shared) + int(linked)]:
                    key = f"{a}_{gate}_"
                    counts[key+"all"] += 1
                    if obj == plan["x"]:
                        counts[key+"x"] += 1
                        counts[key+"proposals"] += sum(u < RULES.eta for u in d[seeker][3:5])
        state = advance(live, state, RULES, d)
        if state.targets != paths["keep_A_P_base"][t]:
            raise ValueError("early draw alignment")
    return {f"{a}_{g}_{k}": counts[f"{a}_{g}_{k}"]
            for a, g, k in product(ASSIGNMENTS, GATES, ("all", "x", "proposals"))}


def contrasts(row, context):
    points = {}
    for k, gate in enumerate(GATES):
        h = f = 0
        for a in ASSIGNMENTS:
            i, j = owners(row, a)
            key = f"{context}_{a}_{gate}_"
            base = row[key+"base_target"]
            h += int(base == i) - int(base == j)
            f += int(base == i) - int(row[key+"pause_target"] == i)
        points[f"L{43+k}"] = h / 2
        points[f"L{46+k}"] = f / 2
    points["L49"] = points["L43"] - points["L44"]
    points["L50"] = points["L44"] - points["L45"]
    return points


def measure(record):
    n, seed, arm = record["n"], record["seed"], record["arm"]
    inputs, world, _, rng = start(n, seed, arm)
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
    paths = fork["paths"]
    if row["selection"] != "usable":
        if paths is not None:
            raise ValueError("unexpected paths")
        return row
    expected = {"_".join(k) for k in product(CONTEXTS, ASSIGNMENTS, GATES, VARIANTS)}
    if not paths or set(paths) != expected:
        raise ValueError("incorrect branches")
    row.update({k: plan[k] for k in ("a", "b", "c", "x", "y")})
    row.update(demand=len(plan["seekers"]), paths=len(paths), updates=0)
    for context in CONTEXTS:
        initial = post.targets if context == "keep" else [NONE]*n
        for a, gate in product(ASSIGNMENTS, GATES):
            prefix = f"{context}_{a}_{gate}_"
            for variant in VARIANTS:
                key = prefix + variant
                row[key+"_target"], row[key+"_hit"] = observe(paths[key], initial, v)
                row["updates"] += len(paths[key]) - 1
            change = paths[prefix+"base"][:WINDOW+1] != paths[prefix+"pause"][:WINDOW+1]
            if not change and paths[prefix+"base"] != paths[prefix+"pause"]:
                raise ValueError("divergence after an inactive pause")
            row[prefix+"changed"] = int(change)
        row.update({context+"_"+k: v for k, v in contrasts(row, context).items()})
    rng.random((len(history), N, 9))
    draws = rng.random((WINDOW, N, 9)).tolist()
    row.update(opportunities(live, post, plan, draws, paths))
    for a, gate, c in product(ASSIGNMENTS, GATES, CONTEXTS):
        if row[f"{c}_{a}_{gate}_changed"] and not row[f"{a}_{gate}_proposals"]:
            raise ValueError("pause changed a ballot without an X proposal")
    return row


def decision(claim, context, values):
    m = len(values)
    wins, losses = sum(x > 0 for x in values), sum(x < 0 for x in values)
    n = wins + losses
    tail = sum(comb(n, k) for k in range(wins, n+1))
    # Every contrast is an integer number of half units, including L49 and L50.
    total = sum(int(2*x) for x in values)
    margin = MARGINS[claim]
    passed = 100*total >= 2*m*margin and 320*tail <= 2**n
    return dict(claim=claim, context=context, observations=m, wins=wins, ties=m-n,
                losses=losses, effect=100*total/(2*m) if m else None,
                margin=margin, p=tail/2**n, passed=passed if m >= 40 else None)


def events(rows, context, gate):
    counts = Counter()
    for row in rows:
        for a in ASSIGNMENTS:
            i, j = owners(row, a)
            key = f"{context}_{a}_{gate}_"
            counts["changed"] += row[key+"changed"]
            counts["opportunity"] += row[f"{a}_{gate}_x"] > 0
            counts["proposed"] += row[f"{a}_{gate}_proposals"] > 0
            for variant in VARIANTS:
                target = row[key+variant+"_target"]
                category = {i: "i", j: "j", None: "miss"}.get(target, "other")
                counts[variant+"_"+category] += 1
            if row[f"{a}_{gate}_x"]:
                counts["exposed_i"] += row[key+"base_target"] == i
    keys = [f"{v}_{k}" for v in VARIANTS for k in ("i", "j", "other", "miss")]
    keys.extend(("changed", "opportunity", "proposed", "exposed_i"))
    return dict({k: counts[k] for k in keys}, assignments=2*len(rows))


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
    opportunities_by_arm = {}
    for a, g in product(ASSIGNMENTS, GATES):
        key = f"{a}_{g}"
        opportunities_by_arm[key] = dict(
            all=sum(r[key+"_all"] for r in usable), x=sum(r[key+"_x"] for r in usable),
            exposed=sum(r[key+"_x"] > 0 for r in usable),
            proposed=sum(r[key+"_proposals"] > 0 for r in usable))
    results = dict(trials=len(rows), coverage={k: coverage[k] for k in GROUPS},
                   selection={k: selection[k] for k in ("no_X", "no_Y", "no_c", "usable")},
                   paths=sum(r["paths"] for r in usable), updates=sum(r["updates"] for r in usable),
                   opportunities=opportunities_by_arm,
                   events={c: {g: events(usable, c, g) for g in GATES} for c in CONTEXTS},
                   checks=checks, verdicts=verdicts)
    columns = dict.fromkeys(k for row in rows for k in row)
    return results, [columns | row for row in rows]

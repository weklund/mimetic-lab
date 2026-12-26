"""Reconstruct E3e eligibility, paired differences and exact directional tests."""

from collections import Counter
from math import comb

from eval.e2.model import NONE, State
from eval.e3.model import FOLLOW, control_draws, remove
from eval.e3.score import check
from eval.e3b.score import GROUPS, entry, leader
from .model import (ASSIGNMENTS, CONTEXTS, DIAGNOSTIC, N, WINDOW, keys, owners, select,
                    start, variants)

MARGINS = {"L37": 1, "L38": 10, "L39": 5, "L40": 5, "L41": 2, "L42": 2}
SCALE = {claim: 4 if claim == "L37" else 2 for claim in MARGINS}
VARIANTS = ("base", "bare", "split", "pause", "thin", "thick", "protect")


def observe(ballots, initial, v, i, panel):
    if not DIAGNOSTIC + 1 <= len(ballots) <= FOLLOW + 1 or ballots[0] != initial:
        raise ValueError("wrong initial ballot or horizon")
    hit = target = None
    for t, votes in enumerate(ballots):
        check(votes, N, {v})
        if 0 < t <= WINDOW and any(votes[m] == i for m in panel):
            raise ValueError("protected vote escaped")
        if t and hit is None:
            j, count = leader(votes)
            if count == N - 2:
                hit, target = t, j
    if len(ballots) != 1 + max(DIAGNOSTIC, hit or FOLLOW):
        raise ValueError("wrong endpoint for first exact hit")
    return target, hit, ballots[DIAGNOSTIC].count(i)


def contrasts(rows, plan):
    """Numerators in quarters (L37) or halves (L38 to L42), once per seed."""
    totals = Counter()
    for assignment in ASSIGNMENTS:
        i, j = owners(plan, assignment)
        c = plan["c"]
        ids = rows[assignment]
        base = ids["base"]
        gap = int(base == i) - int(base == j)
        totals["L37"] += (int(base == j) - int(base == c)
                          - int(ids["bare"] == j) + int(ids["bare"] == c))
        totals["L38"] += gap
        totals["L39"] += gap - int(ids["split"] == i) + int(ids["split"] == j)
        totals["L40"] += int(base == i) - int(ids["pause"] == i)
        if "thin" in ids:
            totals["L41"] += int(ids["thin"] == i) - int(ids["thick"] == i)
        if "protect" in ids:
            totals["L42"] += int(base == i) - int(ids["protect"] == i)
    return {k: totals[k] / SCALE[k] for k in MARGINS if k in totals}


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
            raise ValueError("unexpected follow-up")
        return row
    if not fork:
        raise ValueError("missing intervention plan")
    state = State(**fork["trigger"])
    if state.targets != history[-1]:
        raise ValueError("wrong trigger ballot")
    _, repairs = control_draws(n, seed)
    live, post = remove(world, state, v, repairs[0])
    if (live._asdict(), post._asdict()) != (fork["world"], fork["state"]):
        raise ValueError("incorrect repair")
    plan = select(live, post, v, h, w, seed)
    if fork["plan"] != plan:
        raise ValueError("wrong focal IDs, panel or network transfer")
    paths = fork["paths"]
    row["selection"] = plan["reason"]
    if row["selection"] != "usable":
        if paths is not None:
            raise ValueError("unexpected paths")
        return row
    row.update({key: plan[key] for key in ("a", "b", "c", "x", "y")})
    row.update(demand=len(plan["seekers"]), a_wants=int(plan["a"] in plan["seekers"]),
               b_wants=int(plan["b"] in plan["seekers"]),
               from_a=int(bool(plan["edges"][0])), from_b=int(bool(plan["edges"][1])),
               panels=int("protect" in variants(plan)), paths=0, updates=0)
    expected = set()
    for context in CONTEXTS:
        initial = post.targets if context == "keep" else [NONE]*n
        ids = {}
        for k, assignment in enumerate(ASSIGNMENTS):
            i, _ = owners(plan, assignment)
            ids[assignment] = {}
            for variant in variants(plan):
                key = f"{context}_{assignment}_{variant}"
                expected.add(key)
                panel = plan["panels"][k] if variant == "protect" else []
                if key not in paths:
                    raise ValueError("missing path")
                target, hit, support = observe(paths[key], initial, v, i, panel)
                ids[assignment][variant] = target
                row[key + "_target"] = target
                row[key + "_hit"] = hit
                row[key + "_votes20"] = support
                row["paths"] += 1
                row["updates"] += len(paths[key]) - 1
        control = f"{context}_A_relabel"
        expected.add(control)
        if paths.get(control) != paths[f"{context}_A_base"]:
            raise ValueError("label check failed")
        row.update({context+"_"+claim: x for claim, x in contrasts(ids, plan).items()})
    if set(paths) != expected:
        raise ValueError("extra paths")
    return row


def decision(claim, context, values):
    m = len(values)
    wins, losses = sum(x > 0 for x in values), sum(x < 0 for x in values)
    n = wins + losses
    tail = sum(comb(n, k) for k in range(wins, n + 1))
    scale = SCALE[claim]
    total = sum(int(x * scale) for x in values)
    margin = MARGINS[claim]
    meets = 100 * total >= m * scale * margin
    passed = (meets and 240 * tail <= 2**n) if m >= 40 else None
    return dict(claim=claim, context=context, observations=m, wins=wins, ties=m-n,
                losses=losses, effect=100*total/(m*scale) if m else None,
                margin=margin, p=tail/2**n, passed=passed)


def verdict(checks):
    outcomes = [t["passed"] for t in checks]
    if None in outcomes:
        return "stated"
    return "reproduced" if all(outcomes) else "refuted"


def events(rows, context, variant):
    counts = Counter()
    for row in rows:
        for assignment in ASSIGNMENTS:
            key = f"{context}_{assignment}_{variant}"
            if key + "_target" not in row:
                continue
            target = row[key + "_target"]
            i, j = owners(row, assignment)
            category = {i: "i", j: "j", row["c"]: "c", None: "miss"}.get(target, "other")
            counts[category] += 1
            counts["paths"] += 1
            counts["votes20"] += row[key + "_votes20"]
            counts["early_i"] += target == i and row[key + "_hit"] <= WINDOW
    n = counts["paths"]
    fields = ("paths", "i", "j", "c", "other", "miss", "early_i", "votes20")
    return dict({k: counts[k] for k in fields}, hits=n-counts["miss"],
                share20=counts["votes20"]/((N-2)*n) if n else None)


def summarize(records):
    rows = []
    for key, record in zip(keys(), records, strict=True):
        if key != (record["n"], record["seed"], record["arm"]):
            raise ValueError("wrong key or order")
        rows.append(measure(record))
    usable = [r for r in rows if r.get("selection") == "usable"]
    coverage = Counter(r["entry"] for r in rows)
    selection = Counter(r.get("selection") for r in rows)
    edges = Counter((r["from_a"], r["from_b"]) for r in usable)
    checks, verdicts = [], {}
    for claim in MARGINS:
        pair = []
        for context in CONTEXTS:
            key = context + "_" + claim
            pair.append(decision(claim, context, [r[key] for r in usable if key in r]))
        checks.extend(pair)
        verdicts[claim] = verdict(pair)
    results = dict(trials=len(rows), coverage={k: coverage[k] for k in GROUPS},
                   selection={k: selection[k] for k in ("no_X", "no_Y", "no_c", "usable")},
                   transfers=dict(both=edges[1, 1], only_a=edges[1, 0],
                                  only_b=edges[0, 1], neither=edges[0, 0]),
                   panels=sum(r["panels"] for r in usable),
                   paths=sum(r["paths"] for r in usable), label_checks=2*len(usable),
                   updates=sum(r["updates"] for r in usable),
                   events={c: {k: events(usable, c, k) for k in VARIANTS} for c in CONTEXTS},
                   checks=checks, verdicts=verdicts)
    columns = dict.fromkeys(k for row in rows for k in row)
    return results, [columns | row for row in rows]

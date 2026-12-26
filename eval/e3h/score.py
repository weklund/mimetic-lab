"""E3h. Pair first exact identities, count switches and apply registered tests."""

from collections import Counter
from decimal import Decimal
from math import comb

from eval.e2.model import NONE, State
from eval.e3.model import FOLLOW, control_draws, remove
from eval.e3b.score import GROUPS, entry
from eval.e3g.score import observe
from .model import CONDITIONS, CONTEXTS, EVENTS, WINDOW, keys, select, start

NAMES = tuple(f"{c}_{u}_{g}" for c in CONTEXTS for u in CONDITIONS for g in CONDITIONS[u])
CELLS = ("same", "switch", "lost", "gained", "neither")
FLOORS = {f"L{k}": 5 for k in (66, 67, 68, 69, 70, 71, 78)} | {"L79": 1}
TIME = ("L75", "L76", "L77")
MARGINS = {f"L{k}": 5 if k == 80 else 2 for k in (72, 73, 74, 75, 76, 77, 80, 81)}
CLAIMS = tuple(f"L{k}" for k in range(66, 82))


def cell(before, after):
    if before is None:
        return "neither" if after is None else "gained"
    if after is None:
        return "lost"
    return "same" if before == after else "switch"


def contrasts(row):
    def target(g, c="erase", u="withdraw"):
        return row[f"{c}_{u}_{g}_target"]

    def holder(g, u="withdraw"):
        return int(target(g, u=u) == row["a"])

    def wait(g):
        return row[f"erase_withdraw_{g}_hit"] or FOLLOW+1

    values = {}
    for k, g in enumerate("BCD"):
        for context, number in (("erase", 66), ("keep", 69)):
            status = cell(target("A", context), target(g, context))
            values[f"L{number+k}"] = int(status == "switch")
        values[f"L{72+k}"] = (holder(g)-holder("A")) * (1 if g == "B" else -1)
        values[f"L{75+k}"] = wait("A") - wait(g)
    values["L78"] = int(cell(target("I"), target("D")) == "switch")
    values["L79"] = int(cell(target("K"), target("B")) == "switch")
    values["L80"] = holder("A", "retain") - holder("A")
    values["L81"] = values["L80"] - (holder("B", "retain") - holder("B"))
    return {k: values[k] for k in CLAIMS}


def validate_counts(counts, mechanism, condition, length):
    if set(counts) != set(EVENTS) or any(type(n) is not int or n < 0 for n in counts.values()):
        raise ValueError("bad event counts")
    for field, rules in (("historical", "BK"), ("retaliation", "C"), ("invitation", "DI"),
                         ("threat", "DI"), ("sanction", "D")):
        if counts[field] and mechanism not in rules:
            raise ValueError("wrong mechanism event")
    if counts["x_after"] and (mechanism != "B" or condition != "withdraw" or length <= WINDOW):
        raise ValueError("incorrect X history")
    if (counts["x_after"] > counts["historical"] or
            not counts["sanction"] <= counts["threat"] <= counts["invitation"]):
        raise ValueError("impossible event counts")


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
    paths = fork["paths"]
    if row["selection"] != "usable":
        if paths is not None:
            raise ValueError("unexpected branches")
        return row
    if not paths or set(paths) != set(NAMES):
        raise ValueError("incorrect branch set")
    row.update({k: plan[k] for k in ("a", "b", "c", "x", "y")})
    row.update(demand=len(plan["seekers"]), paths=len(paths), updates=0)
    for key in NAMES:
        c, u, g = key.split("_")
        initial = post.targets if c == "keep" else [NONE]*n
        ballots, counts = paths[key]["ballots"], paths[key]["counts"]
        row[key+"_target"], row[key+"_hit"] = observe(ballots, initial, v)
        row["updates"] += len(ballots)-1
        validate_counts(counts, g, u, len(ballots)-1)
        row.update({key+"_"+k: counts[k] for k in EVENTS})
        if u == "withdraw":
            comparison = c+"_retain_"+("B" if g == "K" else g)
            if ballots[:WINDOW+1] != paths[comparison]["ballots"][:WINDOW+1]:
                raise ValueError("different ballots before withdrawal")
        if g == "D" and not counts["sanction"] and ballots != paths[f"{c}_{u}_I"]["ballots"]:
            raise ValueError("divergence without sanction")
        if g == "B" and not counts["historical"] and ballots != paths[f"{c}_{u}_A"]["ballots"]:
            raise ValueError("divergence without historical proposal")
    row.update(contrasts(row))
    return row


def decision(claim, values):
    m = len(values)
    positive, negative = sum(x > 0 for x in values), sum(x < 0 for x in values)
    total = sum(values)
    scale = 1 if claim in TIME else 100
    if claim in FLOORS:
        if any(x not in (0, 1) for x in values):
            raise ValueError("switch indicators must be binary")
        threshold = FLOORS[claim]
        # Test the nonzero floor over every seed. Misses are nonswitches.
        den = 100 // threshold
        num = sum(comb(m, j) * (den-1)**(m-j) for j in range(positive, m+1))
        denom = den**m
        size = 100*total > m*threshold
        test = "switch"
    else:
        threshold = MARGINS[claim]
        n = positive + negative
        num = sum(comb(n, j) for j in range(positive, n+1))
        denom = 2**n
        size = scale*total >= m*threshold
        test = "sign"
    passed = size and 320*num <= denom
    # Decimal text preserves very small tails. The decision uses exact integers.
    return dict(claim=claim, test=test, observations=m, positive=positive, zero=m-positive-negative,
                negative=negative, effect=scale*total/m if m else None, threshold=threshold,
                p=format(Decimal(num)/Decimal(denom), ".10g"),
                passed=passed if m >= 40 else None)


def branch(rows, key):
    n = len(rows)
    hits = sum(r[key+"_hit"] is not None for r in rows)
    return dict(paths=n, hits=hits, miss=n-hits, holder=sum(r[key+"_target"] == r["a"] for r in rows),
                capped=sum(r[key+"_hit"] or FOLLOW+1 for r in rows),
                counts={k: sum(r[key+"_"+k] for r in rows) for k in EVENTS},
                active={k: sum(r[key+"_"+k] > 0 for r in rows) for k in EVENTS})


def partition(rows, left, right):
    counts = Counter(cell(r[left+"_target"], r[right+"_target"]) for r in rows)
    joint = counts["same"] + counts["switch"]
    return dict({k: counts[k] for k in CELLS},
                fraction=counts["switch"]/len(rows) if rows else None,
                conditional=counts["switch"]/joint if joint else None)


def comparisons():
    for c in CONTEXTS:
        for u in CONDITIONS:
            for left, right in ("AB", "AC", "AD", "AI", "ID"):
                yield f"{c}_{u}_{left}{right}", f"{c}_{u}_{left}", f"{c}_{u}_{right}"
        yield c+"_withdraw_KB", c+"_withdraw_K", c+"_withdraw_B"
        for g in CONDITIONS["retain"]:
            yield f"{c}_loss_{g}", f"{c}_retain_{g}", f"{c}_withdraw_{g}"


def summarize(records):
    rows = []
    for key, record in zip(keys(), records, strict=True):
        if key != (record["n"], record["seed"], record["arm"]):
            raise ValueError("wrong key or order")
        rows.append(measure(record))
    usable = [r for r in rows if r.get("selection") == "usable"]
    coverage = Counter(r["entry"] for r in rows)
    selection = Counter(r.get("selection") for r in rows)
    checks = [decision(claim, [r[claim] for r in usable]) for claim in CLAIMS]
    states = {None: "stated", True: "reproduced", False: "refuted"}
    results = dict(trials=len(rows), coverage={k: coverage[k] for k in GROUPS},
                   selection={k: selection[k] for k in ("no_X", "no_Y", "no_c", "usable")},
                   paths=sum(r["paths"] for r in usable), updates=sum(r["updates"] for r in usable),
                   branches={key: branch(usable, key) for key in NAMES},
                   pairs={key: partition(usable, a, b) for key, a, b in comparisons()},
                   checks=checks, verdicts={t["claim"]: states[t["passed"]] for t in checks})
    columns = dict.fromkeys(k for row in rows for k in row)
    return results, [columns | row for row in rows]

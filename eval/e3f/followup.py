"""Post-registration E3f diagnostics for desire sources and first accusations."""

from collections import Counter
import csv
import gzip
import json

from eval.e2.model import NONE, State, World, advance, prestige
from eval.e3.model import FOLLOW
from .__main__ import ROOT, verify
from .model import ASSIGNMENTS, N, RULES, WINDOW, setup, start, step


def remember(source, old, new):
    """A copy of an already desired object does not start a new spell."""
    for k, obj in enumerate(new.desires):
        if obj != old.desires[k]:
            source[k] = old.models[k]


def before_removal(record):
    _, world, state, rng = start(N, record["seed"], record["arm"])
    source = [NONE]*N
    for votes in record["targets"]:
        old = state
        state = advance(world, old, RULES, rng.random((N, 9)).tolist())
        remember(source, old, state)
        if state.targets != votes:
            raise ValueError("entry replay mismatch")
    if state._asdict() != record["fork"]["trigger"]:
        raise ValueError("wrong trigger state")
    return source, rng.random((FOLLOW, N, 9)).tolist()


def first_vote(i, world, old, new, eligible, draws):
    """No earlier vote names i. Only new rivalry proposals can introduce i."""
    if i in old.targets:
        raise ValueError("expected first accusation")
    origins = set()
    for j, vote in enumerate(new.targets):
        if vote != i:
            continue
        if j in eligible and draws[j][3] < RULES.eta:
            origins.add("over_X")
            continue
        obj = old.desires[i]
        if (obj != NONE and world.holders[obj] == j == old.models[i]
                and old.desires[j] == obj and draws[i][4] < RULES.eta):
            origins.add("other_object")
        else:
            raise ValueError("unexplained first vote")
    if len(origins) != 1:
        raise ValueError("ambiguous first vote")
    return origins.pop()


def trace(row, fork, assignment, source, future, early, selected, delayed):
    plan = fork["plan"]
    i, x = plan[assignment.lower()], plan["x"]
    world, state, _ = setup(World(**fork["world"]), State(**fork["state"]),
                            plan, assignment, "erase", "base")
    key = f"erase_{assignment}_M_base"
    path = fork["paths"][key]
    wins = row[key+"_target"] == str(i)
    end = max(WINDOW, int(row[key+"_hit"])) if wins else WINDOW
    count = 0
    origin = None
    for t, d in enumerate(future[:end], 1):
        old = state
        ranks = prestige(world, old.models)
        eligible = [k for k in range(N) if k != i and old.desires[k] == x == old.desires[i]
                    and old.models[k] == i and abs(ranks[k] - ranks[i]) <= RULES.tau]
        if t <= WINDOW:
            count += len(eligible)
            for k in eligible:
                early["pairs"] += 1
                early["mutual"] += old.models[i] == k
                early[{NONE: "initial", i: "holder"}.get(source[k], "other")] += 1
        state = step(world, old, d, "M")
        if path[t] != state.targets:
            raise ValueError("continuation replay mismatch")
        if wins and origin is None and i in state.targets:
            origin = first_vote(i, world, old, state, eligible, d)
        remember(source, old, state)
    if count != int(row[assignment+"_M_x"]):
        raise ValueError("opportunity count differs from ledger")
    if wins:
        if origin is None:
            raise ValueError("missing first accusation")
        selected[origin] += 1
        if not count:
            delayed[origin] += 1


def analyze():
    early, selected, delayed = Counter(), Counter(), Counter()
    with gzip.open(ROOT / "trials.jsonl.gz") as raw, (ROOT / "outcomes.csv").open() as ledger:
        for line, row in zip(raw, csv.DictReader(ledger), strict=True):
            if row["selection"] != "usable":
                continue
            record = json.loads(line)
            source, future = before_removal(record)
            for a in ASSIGNMENTS:
                trace(row, record["fork"], a, source.copy(), future, early, selected, delayed)
    return dict(early=early, selected=selected, no_early_opportunity=delayed)


if __name__ == "__main__":
    verify()
    print(json.dumps(analyze(), indent=2))

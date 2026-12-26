"""Exploratory E3g audits of switching and remembered rivalry, erase/base."""

from collections import Counter
import csv
import gzip
import json

from eval.e2.model import State, World, prestige, streams
from eval.e3e.model import owners
from .__main__ import ROOT, verify
from .model import ASSIGNMENTS, FOLLOW, N, RULES, Memory, setup, step


def switches(row, a, counts):
    i, _ = owners(row, a)
    prefix = f"erase_{a}_"
    before = row[prefix+"M_base_target"]
    for rule, totals in counts.items():
        after = row[prefix+rule+"_base_target"]
        totals["paths"] += 1
        totals["different_people"] += bool(before and after and before != after)
        totals["lost_agreement"] += bool(before and not after)
        totals["gained_agreement"] += bool(after and not before)
        totals["into_holder"] += before != i and after == i
        totals["away_from_holder"] += before == i and after != i
        totals["only_M_eligible"] += bool(row[prefix+"M_eligible"] and
                                          not row[prefix+rule+"_eligible"])
        totals["only_rule_eligible"] += bool(row[prefix+rule+"_eligible"] and
                                             not row[prefix+"M_eligible"])


def trace(fork, a, draws, totals):
    plan = fork["plan"]
    i, _ = owners(plan, a)
    x = plan["x"]
    prefix = f"erase_{a}_"
    path = fork["paths"][prefix+"R_base"]
    baseline = fork["paths"][prefix+"M_base"]
    active = fork["diagnostics"][prefix+"R"]["remembered"]
    if active is None:
        if baseline != path:
            raise ValueError("paths diverged without remembered eligibility")
        return
    totals["any_object"] += 1
    totals["changed_ballots"] += path != baseline
    world, state, _ = setup(World(**fork["world"]), State(**fork["state"]),
                            plan, a, "erase", "base")
    memory = Memory.fresh(fork["source"])
    admitted = proposed = False
    for t, votes in enumerate(path[1:]):
        d = draws[t]
        ranks = prestige(world, state.models)
        for seeker, holder, obj in memory.rivals:
            if (obj == x and holder == i and state.models[seeker] != i
                    and abs(ranks[seeker] - ranks[i]) <= RULES.tau):
                admitted = True
                proposed |= min(d[seeker][3:5]) < RULES.eta
        state, _ = step(world, state, d, "R", memory, x, False)
        if state.targets != votes:
            raise ValueError("R replay mismatch")
    totals["x_eligible"] += admitted
    totals["x_proposal"] += proposed


def analyze():
    counts = {g: Counter() for g in "ORD"}
    memory = Counter()
    with gzip.open(ROOT / "trials.jsonl.gz") as raw, (ROOT / "outcomes.csv").open() as ledger:
        for line, row in zip(raw, csv.DictReader(ledger), strict=True):
            if row["selection"] != "usable":
                continue
            record = json.loads(line)
            _, rng, _ = streams(N, record["seed"])
            rng.random((len(record["targets"]), N, 9))
            draws = rng.random((FOLLOW, N, 9)).tolist()
            for a in ASSIGNMENTS:
                switches(row, a, counts)
                trace(record["fork"], a, draws, memory)
    return dict(comparisons=counts, memory=memory)


if __name__ == "__main__":
    verify()
    print(json.dumps(analyze(), indent=2))

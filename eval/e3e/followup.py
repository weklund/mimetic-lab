"""Exploratory E3e desire subgroups and temporary refusal outcomes."""

from collections import Counter, defaultdict
import csv
import gzip
import json

from eval.e2.model import State, World, advance, streams
from .__main__ import ROOT, verify
from .model import ASSIGNMENTS, CONTEXTS, N, RULES, WINDOW

CLAIMS = ("L38", "L39", "L40")


def seekers(record):
    """Count potential holders wanting X on entry and before any of updates 1..5."""
    fork = record["fork"]
    plan = fork["plan"]
    world, state = World(**fork["world"]), State(**fork["state"])
    candidates = {plan["a"], plan["b"]}
    # A/base preserves the original holdings. Ballots never drive desire or model choice.
    _, rng, _ = streams(N, record["seed"])
    rng.random((len(record["targets"]), N, 9))
    seen = set()
    for t in range(1, WINDOW + 1):
        seen.update(i for i in candidates if state.desires[i] == plan["x"])
        if t == 1:
            entry = len(seen)
        state = advance(world, state, RULES, rng.random((N, 9)).tolist())
        if state.targets != fork["paths"]["keep_A_base"][t]:
            raise ValueError("early replay differs from A/base")
    return entry, len(seen)


def refusal(fork, row, context, counts):
    for k, assignment in enumerate(ASSIGNMENTS):
        plan = fork["plan"]
        holder = plan[assignment.lower()]
        panel = plan["panels"][k]
        key = f"{context}_{assignment}_"
        base, protect = (fork["paths"][key + var] for var in ("base", "protect"))
        veto = next((t for t in range(1, WINDOW + 1)
                     if any(base[t][j] == holder for j in panel)), None)
        change = next((t for t, (u, v) in enumerate(zip(base, protect)) if u != v), None)
        if veto != change or (veto is None and base != protect):
            raise ValueError("unexpected first difference")
        before, after = (row[key + var + "_target"] for var in ("base", "protect"))
        counts["paths"] += 1
        counts["veto"] += veto is not None
        counts["into"] += before != str(holder) and after == str(holder)
        if before == str(holder) and after != before:
            counts["away"] += 1
            counts["another"] += bool(after)
            counts["miss"] += not after
            counts["panel"] += bool(after) and int(after) in panel
            counts["early"] += int(row[key + "base_hit"]) <= WINDOW


def analyze():
    groups = defaultdict(Counter)
    shifts = {c: Counter() for c in CONTEXTS}
    with gzip.open(ROOT / "trials.jsonl.gz") as raw, (ROOT / "outcomes.csv").open() as ledger:
        for line, row in zip(raw, csv.DictReader(ledger), strict=True):
            if row["selection"] != "usable":
                continue
            record = json.loads(line)
            entry, ever = seekers(record)
            if entry != int(row["a_wants"]) + int(row["b_wants"]):
                raise ValueError("entry desire mismatch")
            for label in (f"entry_{entry}", f"window_{ever}"):
                group = groups[label]
                group["n"] += 1
                for context in CONTEXTS:
                    for claim in CLAIMS:
                        key = f"{context}_{claim}"
                        group[key] += float(row[key])
            for context in CONTEXTS:
                refusal(record["fork"], row, context, shifts[context])
    return {label: {k: v if k == "n" else 100*v/g["n"] for k, v in g.items()}
            for label, g in sorted(groups.items())}, shifts


if __name__ == "__main__":
    verify()
    groups, shifts = analyze()
    print(json.dumps(dict(points=groups, refusal=shifts), indent=2))

"""Exploratory R1 diagnostics. Replay the reference without changing any score."""

from collections import Counter
import json

from .archive import records
from .experiment import trial
from .score import outcome, verify


def persists(votes, original):
    # After one deletion, the vacancy and the target cannot vote for the target.
    return 5 * votes.count(original) > 4 * (len(votes) - 2)


def persistence(record, ballots, counts):
    original = record["removed"]
    counts["triggers"] += 1
    if original == record["random"]:
        counts["same_removal"] += 1
        return
    counts["spared"] += 1
    counts["at_deletion"] += persists(ballots[0], original)
    counts["after_one"] += persists(ballots[1], original)


def respite(paths, counts):
    waits = {}
    for name in ("selected", "random", "clear"):
        cross = paths[name]["cross"]
        waits[name] = 100 if cross is None else cross - 1
        counts[name + "_total"] += waits[name]
    delta = waits["selected"] - waits["clear"]
    counts["pairs"] += 1
    counts["longer" if delta > 0 else "shorter" if delta < 0 else "tied"] += 1
    counts["longer_by_ten_or_more"] += delta >= 10
    counts["shorter_by_ten_or_more"] += delta <= -10
    counts["both_capped"] += waits["selected"] == waits["clear"] == 100


def possession(state, assignment, counts):
    # Use the repaired state shared by both assignments, before the first update.
    a, b, x, _ = assignment
    wants = {i for i, obj in enumerate(state.desires) if obj == x}
    models = {state.models[i] for i in wants if state.models[i] != i}
    counts["eligible"] += 1
    counts["original_wants"] += a in wants
    counts["original_wants_and_is_model"] += a in wants and a in models
    counts["no_candidate_with_both"] += not ({a, b} & wants & models)
    neither = not ({a, b} & wants)
    counts["neither_wants"] += neither
    return neither


def analyze():
    persistence_counts, waits, holders = Counter(), Counter(), Counter()
    subgroups = {"neither_wants": Counter(), "at_least_one_wants": Counter()}
    for record in records():
        if record["setting"] != "reference":
            continue
        traces = {}
        key = (record["setting"], record["seed"])
        if trial(key, traces) != record:
            raise ValueError(f"reference replay mismatch {key}")
        if record["entry"] == "miss":
            continue
        persistence(record, traces["random"], persistence_counts)
        respite(record["paths"], waits)
        if record.get("selection") == "usable":
            neither = possession(traces["post"], record["assignment"], holders)
            group = subgroups["neither_wants" if neither else "at_least_one_wants"]
            row = outcome(record)
            group["n"] += 1
            for name in ("L85_keep", "L85_erase"):
                group[name] += row[name]

    for name in ("selected", "random", "clear"):
        waits[name + "_mean"] = waits.pop(name + "_total") / waits["pairs"]
    for group in subgroups.values():
        for name in ("L85_keep", "L85_erase"):
            group[name + "_pp"] = 100 * group.pop(name) / group["n"]
    return dict(persistence=persistence_counts, respite=waits,
                possession=holders, by_initial_desire=subgroups)


if __name__ == "__main__":
    verify()
    print(json.dumps(analyze(), indent=2))

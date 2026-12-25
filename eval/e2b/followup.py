"""Exploratory identity counts for the 800 scored E2b histories."""

from collections import Counter
import gzip
import json

from .__main__ import ARCHIVE, ROOT, verify
from .model import SCORED
from .score import trajectory


def exact_target(votes):
    """Every actor except the target must name that person. Input has no self votes."""
    for v in votes[:2]:
        if v >= 0 and votes.count(v) == len(votes) - 1:
            return v
    return None


def identities(base=ROOT):
    verify(base)
    totals = {name: Counter(runs=0, hits=0, mismatch=0, later_different=0)
              for name in SCORED}
    with gzip.open(base / ARCHIVE, "rt") as f:
        for line in f:
            record = json.loads(line)
            rule = record["arm"].split("_")[0]
            if rule not in totals:
                continue
            stats = totals[rule]
            stats["runs"] += 1
            history = record["targets"]
            row = trajectory(record["n"], history)
            if row["hit"] is None:
                continue
            stats["hits"] += 1
            first = row["victim"]
            stats["mismatch"] += row["leader"] != first
            # hit is one-based. This slice starts one round after the first hit.
            stats["later_different"] += any(
                exact_target(votes) not in (None, first) for votes in history[row["hit"]:])
    totals["all"] = sum(totals.values(), Counter())
    return totals


if __name__ == "__main__":
    print(json.dumps(identities(), indent=2))

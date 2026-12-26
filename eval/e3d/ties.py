"""Descriptive tie sensitivity on the archived primary invariant starts."""

from collections import Counter
import csv
import gzip
import json

from eval.paired_archive import ARCHIVE, LEDGER
from .__main__ import ROOT, verify
from .model import FORECASTS, PRIMARY


def position(scores, target, low):
    """Inclusive range of ranks a target could occupy under any tie ordering."""
    val = scores[target]
    ahead = sum((x < val if low else x > val) for x in scores.values())
    tied = sum(x == val for x in scores.values())
    return ahead + 1, ahead + tied


def audit():
    counts = {rule: Counter() for rule in FORECASTS.values()}
    with gzip.open(ROOT / ARCHIVE) as archive, (ROOT / LEDGER).open(newline="") as ledger:
        for line, row in zip(archive, csv.DictReader(ledger), strict=True):
            if row["arm"] != PRIMARY or row["kind"] != "invariant":
                continue
            features = json.loads(line)["fork"]["forecasts"]["values"]
            target = int(row["target"])
            for rule, c in counts.items():
                values = features["prestige" if rule in ("high", "low") else rule]
                live = {i: x for i, x in enumerate(values) if i != int(row["removed"])}
                best, worst = position(live, target, rule in ("degree", "low"))
                c["certain"] += worst <= 5
                c["possible"] += best <= 5
                c["observed"] += int(row[rule + "_hit"])
                c["unique_first"] += worst == 1
    return counts


if __name__ == "__main__":
    verify()
    fields = ("certain", "observed", "possible", "unique_first")
    print("rule", *fields)
    for rule, counts in audit().items():
        print(rule, *(counts[k] for k in fields))

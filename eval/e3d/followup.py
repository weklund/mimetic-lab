"""Exploratory ownership and random tie comparisons on E3d's fixed observations."""

from collections import Counter
import csv
from fractions import Fraction
import gzip
import json

from eval.e2.model import NONE
from eval.paired_archive import ARCHIVE, LEDGER
from .__main__ import ROOT, verify
from .model import PRIMARY
from .score import decision
from .ties import position


def demand(world, state, order, tau):
    """Count other people who want each person's holding, optionally applying tau."""
    holders = world["holders"]
    rank = Counter(state["models"])
    status = {i: rank[i] + world["bonus"][i] for i in order}
    counts = Counter()
    for i in order:
        holder = holders[state["desires"][i]]
        if holder in (NONE, i):
            continue
        if tau is None or abs(status[i] - status[holder]) <= tau:
            counts[holder] += 1
    return sorted(order, key=counts.__getitem__, reverse=True)[:5]


def tie_probability(degrees, target):
    first, last = position(degrees, target, low=True)
    slots = max(0, min(5, last) - first + 1)
    return Fraction(slots, last - first + 1)


def distribution(probs):
    """Convolve independent Bernoulli probabilities with exact arithmetic."""
    mass = [Fraction(1)]
    for p in probs:
        mass = [a * (1-p) + b * p for a, b in zip(mass + [0], [0] + mass, strict=True)]
    return mass


def recount():
    counts = Counter()
    probs = []
    with gzip.open(ROOT / ARCHIVE) as archive, (ROOT / LEDGER).open(newline="") as ledger:
        for line, row in zip(archive, csv.DictReader(ledger), strict=True):
            if row["arm"] != PRIMARY or row["kind"] != "invariant":
                continue
            record = json.loads(line)
            f = record["fork"]
            t = int(row["target"])
            order = f["forecasts"]["order"]
            world = f["world"]
            counts["owner"] += t in world["holders"]
            rival = bool(int(row["rivals_hit"]))
            for name, tau in (("raw", None), ("eligible", record["rules"]["tau"])):
                hit = t in demand(world, f["state"], order, tau)
                counts[name, rival, hit] += 1
            degrees = {i: len(world["neighbors"][i]) for i in order}
            probs.append(tie_probability(degrees, t))
            counts["degree"] += int(row["degree_hit"])
    mass = distribution(probs)
    threshold = next(k for k in range(len(mass))
                     if decision("L33", k, len(probs))["status"] == "reproduced")
    return counts, threshold, sum(probs), sum(mass[threshold:])


if __name__ == "__main__":
    verify()
    counts, threshold, expected, passing = recount()
    print("Holders", counts["owner"])
    print("comparison  both  rivals-only  demand-only  neither")
    for name in ("raw", "eligible"):
        print(name, *(counts[name, a, b] for a in (True, False) for b in (True, False)))
    print("L33 observed, minimum, expected, pass probability")
    print(counts["degree"], threshold, float(expected), float(passing))

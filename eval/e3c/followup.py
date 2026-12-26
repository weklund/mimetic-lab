"""Exploratory E3c analysis of matched first targets in the verified ledger."""

from collections import Counter, defaultdict
import csv
from math import comb

from eval.paired_archive import LEDGER
from .__main__ import ROOT, verify


def identities(rows):
    groups = defaultdict(Counter)
    for r in rows:
        if r["entry"] != "accusation":
            continue
        c = groups[r["arm"]]
        c["eligible"] += 1
        a, b = r["name_a_exact"], r["name_b_exact"]
        if a == "" or b == "":
            continue
        c["paired"] += 1
        successes = int(a == r["a"]) + int(b == r["b"])
        c[("neither", "one", "both")[successes]] += 1
        if a == b:
            c["same"] += 1
            if a == r["erase_exact"]:
                c["also_erase"] += 1
                if a == r["original_exact"]:
                    c["all_four"] += 1
    return groups


def minimum_wins(n):
    """Smallest strict majority clearing the registered L26 tail, if any."""
    tail = 0
    for k in range(n, n // 2, -1):
        tail += comb(n, k)
        if 640 * tail > 2**n:
            return k + 1 if k < n else None
    return n // 2 + 1 if n else None


if __name__ == "__main__":
    verify()
    with (ROOT / LEDGER).open(newline="") as f:
        groups = identities(csv.DictReader(f))
    fields = ("eligible", "paired", "both", "one", "neither", "same", "also_erase", "all_four")
    print("arm", *fields, "L26_min_wins")
    for arm, counts in sorted(groups.items()):
        print(arm, *(counts[k] for k in fields), minimum_wins(counts["paired"]))

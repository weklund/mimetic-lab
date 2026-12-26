"""Post hoc E3 holdout comparison. No subgroup decisions or new trials."""

import csv
from collections import defaultdict
from statistics import mean

from eval.paired_archive import LEDGER
from .__main__ import ROOT, verify


def category(row):
    # After removing v, only a non-voter for v can still name someone.
    # The adaptive trigger permits at most one such person on this grid.
    exact, left = int(row["exact"]), int(row["selected_votes"])
    if exact == 1 and left == 0:
        return "exact"
    if exact == 0 and int(row["n"]) == 40 and left in (0, 1):
        return "accusation" if left else "abstention"
    raise ValueError("inconsistent trigger or residual count")


def split(rows):
    groups = defaultdict(list)
    for r in rows:
        if r["trigger"]:
            groups[int(r["n"]), r["arm"], category(r)].append(r)
    for key, group in sorted(groups.items()):
        # L19 is archived in pair-rounds over the final 50 updates.
        yield (*key, len(group), mean(int(r["L18"]) for r in group),
               mean(int(r["L19"]) for r in group) / 50,
               mean(int(r["L20"]) for r in group))


if __name__ == "__main__":
    verify()
    print("N arm entry count L18_rounds L19_pairs L20_rounds")
    with (ROOT / LEDGER).open(newline="") as f:
        for n, arm, label, m, a, b, c in split(csv.DictReader(f)):
            print(n, arm, label, m, f"{a:.2f} {b:.2f} {c:.2f}")

"""Descriptive comparison of the first exact target under retention and erasure."""

from collections import Counter, defaultdict
import csv

from eval.paired_archive import LEDGER
from .__main__ import ROOT, verify


def identities(rows):
    groups = defaultdict(Counter)
    for row in rows:
        if row["entry"] != "accusation":
            continue
        w = row["other"]
        for treatment in ("remove", "clear"):
            kept = row[treatment + "_keep_unanimous"]
            erased = row[treatment + "_erase_unanimous"]
            c = groups[treatment, row["arm"]]
            c["starts"] += 1
            c["kept"] += kept != ""
            c["erased"] += erased != ""
            if kept == "" or erased == "":
                continue
            c["both"] += 1
            if kept != erased:
                c["different"] += 1
                c["toward"] += kept == w
                c["away"] += erased == w
    return groups


if __name__ == "__main__":
    verify()
    with (ROOT / LEDGER).open(newline="") as f:
        groups = identities(csv.DictReader(f))
    fields = ("starts", "kept", "erased", "both", "different", "toward", "away")
    print("treatment arm", *fields)
    for key, counts in sorted(groups.items()):
        print(*key, *(counts[k] for k in fields))

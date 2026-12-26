"""Descriptive audit of lead time among the matched L15 forecasts."""

import csv
from statistics import median

from eval.paired_archive import LEDGER
from .__main__ import ROOT, verify
from .model import SIZES


def horizons(rows):
    by_cell = {}
    for row in rows:
        if row["early_correct"] == "":
            continue
        lead = int(row["hit"]) - int(row["early_round"])
        if lead <= 0:
            raise ValueError("forecast must precede selection")
        rule, exponent = row["arm"].split("_")
        cell = by_cell.setdefault((int(row["n"]), int(exponent)), {})
        cell.setdefault(row["seed"], {})[rule] = lead
    for n in SIZES:
        for gamma in (1, 2):
            pairs = [d for d in by_cell[n, gamma].values() if len(d) == 2]
            shared = [d["shared"] for d in pairs]
            possession = [d["possession"] for d in pairs]
            shorter = sum(s < p for s, p in zip(shared, possession))
            tied = sum(s == p for s, p in zip(shared, possession))
            yield (n, gamma, len(pairs), median(shared), median(possession),
                   shorter, tied, len(pairs) - shorter - tied)


if __name__ == "__main__":
    verify()
    print("n gamma pairs median_shared median_possession shared_shorter tied shared_longer")
    with (ROOT / LEDGER).open(newline="") as f:
        for result in horizons(csv.DictReader(f)):
            print(*result)

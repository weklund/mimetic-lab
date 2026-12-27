"""Exploratory C3h review checks. No new samples or changes to scoring."""

import argparse
import hashlib
import json
from math import gcd

import numpy as np

from eval.c3g.model import simulate
from .model import N, OPENINGS, RULES, draws, inputs
from .schedule import ALL, HERE, PAIRS, USED
from .score import UNIT

EXCEPTION = "257A-248A"


def categories(tape):
    # In any twelve-slot window an absolute alternating sum of twelve means
    # that the two parity classes are internally unanimous on opposite sides.
    def first(weights):
        sums = (tape*weights).cumsum(axis=1, dtype=np.int16)
        reached = abs(sums[:, 12:]-sums[:, :-12]) == 12
        return np.where(reached.any(axis=1), 1+reached.argmax(axis=1), 241)

    agree = first(1)
    oppose = first(np.tile(np.array([1, -1], dtype=np.int8), 126))
    hit = agree <= 240
    ever = oppose <= 240
    return hit, ever, dict(ever_opposed=int(ever.sum()),
                           opposed_first_then_hit=int((hit & (oppose < agree)).sum()),
                           hit_first_then_opposed=int((ever & (agree < oppose)).sum()),
                           opposed_only=int((ever & ~hit).sum()))


def transitions(wide, narrow, opposed):
    gained = narrow & ~wide
    count = int(gained.sum())
    source = int((gained & opposed).sum())
    return dict(gained=count, lost=int((wide & ~narrow).sum()),
                from_opposed_only=source, share=source/count if count else None)


def paired(opening, result, previous):
    start, _, signals = inputs(opening)
    u = draws(opening, "V")
    rows, first = {}, {}
    for panel in ("248A", "257A"):
        path = simulate("V", start, signals, u, ALL[panel])
        cell = result["cells"][opening][panel]
        if hashlib.sha256(path[:, 12:].tobytes()).hexdigest() != cell["sha256"]:
            raise ValueError("Changed ballots")
        hit, opposed, stats = categories(path)
        if hit.sum() != cell["hit"] or stats["opposed_only"] != previous[opening][panel]["opposed_only"]:
            raise ValueError("Parity recount differs")
        rows[panel], first[panel] = stats, (hit, opposed)
    stats = transitions(first["248A"][0], first["257A"][0], first["248A"][1])
    record = result["effects"][opening][EXCEPTION]
    if any(stats[k] != record[k] for k in ("gained", "lost")):
        raise ValueError("Paired switches differ")
    return dict(histories=rows, transitions=stats)


def summarize(result, opening):
    rows = result["effects"][opening]
    cells = result["cells"][opening]
    weights = sum(p.units for p in PAIRS)
    remaining = [p for p in PAIRS if p.key != EXCEPTION]
    reduced = sum(p.units for p in remaining)
    if reduced != 57*3:
        raise ValueError("Expected 57 intact strata")
    def rate(name):
        return cells[name]["hit"]/N
    def sufficient(pair):
        return max(rate(pair.narrow), rate(pair.wide)) + 2*UNIT <= .05
    def average(pairs, field, denominator):
        return sum(p.units*rows[p.key][field]["estimate"] for p in pairs)/denominator
    biggest = max(remaining, key=lambda p: abs(rows[p.key]["D"]["estimate"]))
    switch_max = sum(p.units*(rate(p.narrow)+rate(p.wide)) for p in PAIRS)/weights
    return dict(by_rates=sum(sufficient(p) for p in PAIRS),
                kept_by_rates=sum(sufficient(p) for p in PAIRS if p.keep),
                weighted_rate_sum=switch_max, switch_ceiling=min(1, switch_max+UNIT),
                full_D=average(PAIRS, "D", weights), remaining_D=average(remaining, "D", reduced),
                remaining_Q=average(remaining, "Q", reduced), largest_pair=biggest.key,
                largest_abs_D=abs(rows[biggest.key]["D"]["estimate"]))


def compute():
    if [k for k in USED if gcd(12, *ALL[k]) > 1] != ["248A"]:
        raise ValueError("Disconnected schedules changed")
    previous = json.loads((HERE/"parity.json").read_text())
    result = {}
    lines = ["opening,rule,narrow,wide,D,lower_D,upper_D,Q,lower_Q,upper_Q"]
    for r in RULES:
        data = json.loads((HERE/f"{r}.json").read_text())
        result[r] = {}
        for o in OPENINGS:
            result[r][o] = summarize(data, o)
            for p in PAIRS:
                if p.keep:
                    continue
                row = data["effects"][o][p.key]
                values = [str(row[m][k]) for m in "DQ" for k in ("estimate", "lower", "upper")]
                lines.append(",".join([o, r, p.narrow, p.wide, *values]))
            if r == "V":
                result[r][o].update(paired(o, data, previous))
    return {"followups.json": json.dumps(result, indent=2, sort_keys=True)+"\n",
            "excluded.csv": "\n".join(lines)+"\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for filename, value in compute().items():
        if args.check:
            if (HERE/filename).read_text() != value:
                raise ValueError(filename)
        else:
            (HERE/filename).write_text(value)
    print("Checked C3h concentration, transitions, low rates and excluded pairs")


if __name__ == "__main__":
    main()

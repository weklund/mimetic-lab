"""Exploratory C3m partitions from the frozen tick curves and paired histories."""

import argparse
import csv
import gzip
import json
from io import StringIO

import numpy as np

from .model import ARMS, DEN, FIELDS, HERE, N, ROUTES, RULES, TICKS
from .report import REPORT

START, END = "<!-- C3m followups -->", "<!-- End C3m followups -->"
WINDOWS = {"P": (36, 47), "L": (109, 120)}
REVERSALS = (("PAR", "LAR"), ("PBR", "LBR"))
WITHDRAWALS = (("SZ", "K"), ("IZ", "K"))


def current(curve, field, expected, n=N):
    """Partition world-ticks by the roster at that tick, including both endpoints."""
    first, last = WINDOWS[field]
    original = alternative = 0
    for tick in range(first, last+1):
        a, b = curve[tick]
        if min(a, b) < 0 or a+b > n:
            raise ValueError("Invalid roster counts")
        original += a
        alternative += b
    divided = n*(last-first+1)-original-alternative
    if divided != expected[field] or last-first+1 != DEN[field]:
        raise ValueError(f"Division disagrees with archived {field}")
    return dict(original=original, alternative=alternative, divided=divided)


def histories(records, expected):
    """Partition worlds by targets ever unanimous during ticks 36–95, in either order."""
    original, alternative = (records[:, FIELDS.index(key)] for key in ("O", "M"))
    if np.any(original > 1) or np.any(alternative > 1):
        raise ValueError("Nonbinary hit indicator")
    counts = np.bincount(original + 2*alternative, minlength=4)
    neither, one, other, both = map(int, counts)
    if one+both != expected["O"] or other+both != expected["M"]:
        raise ValueError("Hit counts disagree with archived O or M")
    return dict(original_only=one, alternative_only=other, both=both, neither=neither)


def partitions(rule):
    totals = json.loads((HERE/f"{rule}.json").read_text())["cells"]
    curves = {(r, a): {} for r in ROUTES for a in ARMS}
    with (HERE/f"{rule}.csv").open() as file:
        for row in csv.DictReader(file):
            curve = curves[row["route"], row["arm"]]
            tick = int(row["tick"])
            if tick != len(curve)+1:
                raise ValueError("Missing or duplicate tick")
            curve[tick] = int(row["original"]), int(row["alternative"])
    if any(len(c) != TICKS for c in curves.values()):
        raise ValueError("Incomplete curve")

    raw = gzip.decompress((HERE/f"{rule}.bin.gz").read_bytes())
    # Each world has four schedule bytes before the route-major records begin.
    records = np.frombuffer(raw, "u1", offset=4*N).reshape(len(ROUTES), len(ARMS), N, len(FIELDS))
    result = {}
    for route, block in zip(ROUTES, records, strict=True):
        for arm, rows in zip(ARMS, block, strict=True):
            cell = totals[route][arm]
            for field in WINDOWS:
                result[route, arm, field] = current(curves[route, arm], field, cell)
            result[route, arm, "OM"] = histories(rows, cell)
    return result


def contrasts():
    for rule in RULES:
        counts = partitions(rule)
        for route in ROUTES:
            for field, (start, end) in {**WINDOWS, "OM": (36, 95)}.items():
                history = field == "OM"
                denominator = N if history else N*DEN[field]
                pairs = WITHDRAWALS if history else REVERSALS
                for arm, base in pairs:
                    a, b = counts[route, arm, field], counts[route, base, field]
                    if sum(a.values()) != denominator or sum(b.values()) != denominator:
                        raise ValueError("Incomplete partition")
                    for outcome in a:
                        delta = a[outcome]-b[outcome]
                        yield dict(rule=rule, route=route, start=start, end=end,
                                   unit="world" if history else "world-tick",
                                   treatment=arm, control=base, outcome=outcome,
                                   treatment_count=a[outcome], control_count=b[outcome],
                                   denominator=denominator, difference_count=delta,
                                   difference_pp=100*delta/denominator)


def tables(rows):
    values = {(r["start"], r["end"], r["route"], r["treatment"], r["control"], r["outcome"]):
              r["difference_pp"] for r in rows if r["rule"] == "V"}

    def points(value, digits=2):
        return f"{value:+.{digits}f}".replace("-", "−")

    def table(window, pairs, outcomes, digits=2):
        labels = [name.replace("_", " ").capitalize() for name in outcomes]
        lines = ["| Route | Comparison | " + " | ".join(labels) + " |",
                 "| --- | --- |" + " ---: |"*len(labels)]
        for route in ROUTES:
            if route == "0000":
                continue
            for arm, base in pairs:
                changes = [values[*window, route, arm, base, key] for key in outcomes]
                cells = [points(v, digits) for v in changes]
                lines.append(f"| {route} | {arm} − {base} | " + " | ".join(cells) + " |")
        return "\n".join(lines)

    states = ("original", "alternative", "divided")
    hits = ("original_only", "alternative_only", "both", "neither")
    only, both = (values[36, 95, "1100", "SZ", "K", key] for key in ("alternative_only", "both"))
    return "\n\n".join([
        START,
        "### 1. Which target gained time after repeated reversals?",
        "Compare the same voter reversing four times with reversing only at tick 30. "
        "Each entry measures the change in the share of ticks 36–47 spent in that state, "
        "averaged over worlds. Original and alternative each require all twelve votes.",
        table(WINDOWS["P"], REVERSALS, states),
        "In every comparison, the roster spent less time divided and less time unanimous "
        "for the original. The extra time unanimous for the alternative accounts for both "
        "differences. Measuring division alone hides the change of target.",
        "### 2. Which outcomes became more common after withdrawal?",
        "Compare two voters assigned four blanks each on shared (SZ) or independently drawn "
        "intermediate dates (IZ) with K. Count each world once over ticks 36–95. A world "
        "can reach unanimity for both targets at different times, in either order.",
        table((36, 95), WITHDRAWALS, hits),
        "The biggest gain was in worlds that never reached unanimity during this window. "
        "The share reaching only the alternative also rose. Fewer worlds reached both targets, "
        "so the overall increase in reaching the alternative was smaller. For instance, "
        f"on 1100 with shared dates, {points(only)} points for the alternative alone and "
        f"{points(both)} for both give the {points(only+both)} points in question 4 above. "
        "These are net changes in frequencies. They do not trace individual paths between categories.",
        "### 3. Was a target difference still visible at the end?",
        "Repeat the first comparison over ticks 109–120. Three decimal places show how "
        "little the share of divided ticks changed.",
        table(WINDOWS["L"], REVERSALS, states, digits=3),
        "The division differences straddled zero. The alternative still gained time in all "
        "four estimates as the original lost time. The registered late equivalence test "
        "concerns division alone. These estimates establish neither a lasting effect nor "
        "equivalence for either target.",
        END,
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    rows = list(contrasts())
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    before, tail = REPORT.read_text().split(START)
    _, after = tail.split(END)
    for path, content in [(HERE/"followups.csv", output.getvalue()),
                          (REPORT, before+tables(rows)+after)]:
        if check:
            if path.read_text() != content:
                raise ValueError(f"Stale {path.name}")
        else:
            path.write_text(content)


if __name__ == "__main__":
    main()

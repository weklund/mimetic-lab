"""Registered decisions and deterministic archive for M6d."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from io import StringIO
from math import exp, sqrt

from .exact import checks, swaps, tables
from .laws import require
from .sample import BATCH, EVENTS, GRID, TRIALS, simulate

PAD = Q(28, 1000)


def decision(p, op, target, pad):
    require(op in (">=", "<="), "unknown comparison")
    slack = p-target if op == ">=" else target-p
    if slack >= pad:
        return "reproduced"
    return "refuted" if slack < -pad else "stated"


def verdicts(gates, rows):
    parts = []

    def add(i, test, count, denominator, op, target, pad, status):
        parts.append(dict(claim=i, test=test, count=count, denominator=denominator,
                          value=count/denominator, rule=op, target=float(target),
                          allowance=float(pad), status=status))

    for key, passed in gates.items():
        add(key, "exact", int(passed), 1, "=", 1, 0, "reproduced" if passed else "refuted")
    rates = {(r["rule"], r["n"], r["private_pct"]): r["events"] for r in rows}
    require(len(rates) == len(rows) == len(GRID), "incomplete or duplicate series")

    def check(i, rule, n, event, op, pct, u=10, minus=None):
        num = rates[rule, n, u][event]
        label = f"{rule} N{n} private{u} {event}"
        if minus:
            other, strength, outcome = minus
            num -= rates[other, n, strength][outcome]
            label += f" minus {other} N{n} private{strength} {outcome}"
        pad = PAD*(2 if minus else 1)
        target = Q(pct, 100)
        status = decision(Q(num, TRIALS), op, target, pad)
        add(f"L{i}", label, num, TRIALS, op, target, pad, status)

    check(837, "D", 3200, "release_both", ">=", 50)
    for key in ("release_y", "release_z"):
        check(838, "D", 12800, key, ">=", 80)
        check(840, "M", 51200, key, "<=", 6)
    check(839, "P", 51200, "release_both", ">=", 70)
    check(842, "D", 12800, "adjusted", ">=", 70)
    check(843, "D", 51200, "adjusted", ">=", 90)
    check(844, "M", 51200, "raw_y", ">=", 80, u=5)
    check(844, "M", 51200, "adjusted", "<=", 6, u=5)
    check(845, "D", 51200, "adjusted", ">=", 80, u=5)
    check(846, "D", 51200, "known", ">=", 15, u=5, minus=("D", 5, "adjusted"))
    for r in "MD":
        check(850, r, 12800, "both_z", ">=", 80)
    check(851, "M", 51200, "open_w", ">=", 50)
    check(852, "F", 51200, "open_w", ">=", 50, minus=("M", 10, "open_w"))
    check(853, "D", 51200, "open_w", "<=", 6)
    for part in parts:
        statuses = {r["status"] for r in parts if r["claim"] == part["claim"]}
        part["verdict"] = next(v for v in ("refuted", "stated", "reproduced") if v in statuses)
    require({r["claim"] for r in parts} == {f"L{i}" for i in range(834, 854)}, "decision set")
    return sorted(parts, key=lambda r: r["claim"])


def csv_text(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{v:.10f}" if isinstance(v, float) else v for k, v in row.items()})
    return out.getvalue()


def summary(r):
    data = {k: r[k] for k in ("rule", "n", "private_pct", "trials")}
    for key in EVENTS:
        data[key] = r["events"][key]/TRIALS
        data[key+"_mcse"] = sqrt(data[key]*(1-data[key])/TRIALS)
    return data


def archive(rows):
    histories, effects, contrasts = tables()
    sensitivity = swaps()
    gates = checks(effects, contrasts, sensitivity)
    ledger = verdicts(gates, rows)
    return {"histories.csv": csv_text(histories), "contrasts.csv": csv_text(contrasts),
            "effects.csv": csv_text(effects), "swaps.csv": csv_text(sensitivity),
            "verdicts.csv": csv_text(ledger),
            "power.csv": csv_text([summary(r) for r in rows]),
            "counts.jsonl": "".join(json.dumps(r, allow_nan=False)+"\n" for r in rows)}


def evidence():
    means = len(GRID)*len(EVENTS)
    require(TRIALS % BATCH == 0 and means == 288 and 2*means*exp(-2*TRIALS*float(PAD)**2) < .01,
            "check simultaneous allowance")
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(simulate, GRID))
    return archive(rows)

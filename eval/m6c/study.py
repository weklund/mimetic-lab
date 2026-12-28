"""Registered decisions and deterministic archive for M6c."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from io import StringIO
from math import exp, sqrt

from .laws import exact_checks, require, tables
from .sample import BATCH, EVENTS, GRID, TRIALS, simulate

PAD = Q(22, 1000)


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
    rates = {(r["rule"], r["n"], r["uptake_pct"]): r["events"] for r in rows}
    require(len(rates) == len(rows) == len(GRID), "incomplete or duplicate series")

    def check(i, rule, n, event, op, pct, u=10, minus=None):
        num = rates[rule, n, u][event]
        label = f"{rule} N{n} +{u} {event}"
        if minus:
            other, strength, outcome = minus
            num -= rates[other, n, strength][outcome]
            label += f" minus {other} N{n} +{strength} {outcome}"
        pad = PAD*(2 if minus else 1)
        target = Q(pct, 100)
        status = decision(Q(num, TRIALS), op, target, pad)
        add(f"L{i}", label, num, TRIALS, op, target, pad, status)

    for r in "NE":
        check(815, r, 4800, "persistence", "<=", 5)
    for r in "FLM":
        check(816, r, 1600, "persistence", ">=", 80)
        check(817, r, 4800, "persistence", ">=", 80)
    check(818, "M", 4800, "persistence", ">=", 50, u=5)
    check(819, "E", 12800, "linked", ">=", 20, minus=("E", 10, "persistence"))
    check(821, "M", 1600, "action", ">=", 80)
    for r in "LM":
        check(822, r, 4800, "action", ">=", 80)
    check(823, "M", 4800, "action", ">=", 50, minus=("F", 10, "action"))
    check(824, "F", 12800, "action", ">=", 30)
    check(824, "F", 12800, "any_action", "<=", 5)
    check(825, "M", 4800, "triple", ">=", 10, minus=("M", 10, "action"))
    check(828, "M", 4800, "simple", ">=", 80)
    check(829, "L", 12800, "simple", ">=", 20)
    for r in "NEFL":
        check(830, r, 12800, "strict", "<=", 5)
    check(831, "M", 12800, "strict", ">=", 80)
    check(832, "D", 12800, "strict", ">=", 40)
    check(833, "M", 4800, "simple", ">=", 40, minus=("M", 5, "simple"))
    for part in parts:
        statuses = {r["status"] for r in parts if r["claim"] == part["claim"]}
        part["verdict"] = next(v for v in ("refuted", "stated", "reproduced") if v in statuses)
    require({r["claim"] for r in parts} == {f"L{i}" for i in range(814, 834)}, "decision set")
    return sorted(parts, key=lambda r: r["claim"])


def csv_text(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{v:.10f}" if isinstance(v, float) else v for k, v in row.items()})
    return out.getvalue()


def summary(r):
    data = {k: r[k] for k in ("rule", "n", "uptake_pct", "trials")}
    for key in EVENTS:
        data[key] = r["events"][key]/TRIALS
        data[key+"_mcse"] = sqrt(data[key]*(1-data[key])/TRIALS)
    return data


def archive(rows):
    histories, contrasts, losses = tables()
    gates = exact_checks(contrasts)
    ledger = verdicts(gates, rows)
    return {"histories.csv": csv_text(histories), "contrasts.csv": csv_text(contrasts),
            "loss.csv": csv_text(losses), "verdicts.csv": csv_text(ledger),
            "power.csv": csv_text([summary(r) for r in rows]),
            "counts.jsonl": "".join(json.dumps(r, allow_nan=False)+"\n" for r in rows)}


def evidence():
    means = len(GRID)*len(EVENTS)
    require(TRIALS % BATCH == 0 and means == 300 and 2*means*exp(-2*TRIALS*float(PAD)**2) < .01,
            "check simultaneous allowance")
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(simulate, GRID))
    return archive(rows)

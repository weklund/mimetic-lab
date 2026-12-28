"""Frozen decision rules and replayable evidence. No human claim is scored here."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from io import StringIO
from math import sqrt

import numpy as np

from .analysis import WEIGHTS, analyze
from .checks import audit, planning
from .design import ARMS, OUTCOMES, assign, pool, require, review
from .simulation import EVENTS, GRID, TRIALS, ballots, replies, simulate


def decision(value, relation, target, allowance):
    require(relation in ("<=", ">="), "unknown relation")
    slack = value-target if relation == ">=" else target-value
    if slack >= allowance:
        return "reproduced"
    return "refuted" if slack < -allowance else "stated"


def verdicts(rows, gates):
    require([(r["case"], r["n"], r["k"]) for r in rows] == GRID, "wrong grid")
    require(list(gates) == ["L775", "L776", "L777", "L778"], "missing checks")
    table = [dict(claim=claim, test="exact", value=1, rule="=", target=1, allowance=0,
                  status="reproduced") for claim in gates]
    lookup = {key: r["events"] for key, r in zip(GRID, rows)}

    def rate(case, n=3200, k=16, event="positive"):
        return Fraction(lookup[case, n, k][event], TRIALS)

    def check(num, test, value, rule, threshold, points=2):
        target, allowance = Fraction(threshold, 100), Fraction(points, 100)
        table.append(dict(claim=f"L{num}", test=test, value=float(value), rule=rule,
                          target=float(target), allowance=float(allowance),
                          status=decision(value, rule, target, allowance)))

    nulls = ("flat", "common", "block_null")
    complete = [c for c, n, k in GRID if n == 3200 and k == 16 and c not in ("loss", "selective")]
    check(779, "max null rejection", max(rate(c, event="reject") for c in nulls), "<=", 8)
    check(780, "min complete coverage", min(rate(c, event="coverage") for c in complete), ">=", 92)
    check(781, "audience 3200", rate("audience"), ">=", 80)
    check(782, "block_gap 3200", rate("block_gap"), ">=", 80)
    check(783, "block_gap 4800", rate("block_gap", 4800), ">=", 80)
    check(784, "block_gap K8 minus K32", rate("block_gap", k=8)-rate("block_gap", k=32),
          ">=", 5, 4)
    check(785, "audience equivalence", rate("audience", event="equivalent"), "<=", 50)
    check(786, "audience joint", rate("audience", 6880, event="joint"), ">=", 80)
    check(787, "selective naive", rate("selective", event="naive_positive"), ">=", 20)
    check(787, "selective bounded", rate("selective"), "<=", 8)
    check(788, "loss bounded", rate("loss"), ">=", 50)
    for row in table:
        parts = [r["status"] for r in table if r["claim"] == row["claim"]]
        row["verdict"] = next(s for s in ("refuted", "stated", "reproduced") if s in parts)
    return table


def summary(row):
    n, trials = row["n"], row["trials"]
    den = n*trials//4
    totals = np.array(row["outcomes"])
    target, missing = totals[:, 0], totals[:, 3:].sum(axis=1)
    w = np.array(WEIGHTS["gap"])
    lo = int(w @ target - missing[w < 0].sum())/den
    hi = int(w @ target + missing[w > 0].sum())/den
    out = {k: row[k] for k in ("case", "n", "k", "blocks", "truth", "trials")}
    out.update(minimum=lo, maximum=hi, bias=lo-row["truth"] if not missing.any() else "",
               missing=int(missing.sum())/(n*trials), failures=sum(row["failures"])/(n*trials))
    for event in EVENTS:
        p = row["events"][event]/trials
        out[event] = p
        out[event+"_mcse"] = sqrt(p*(1-p)/trials)
    return out


def example():
    seats = assign(800, 16, 103, pool(25))
    code, failed = ballots(np.random.default_rng(106603), "loss", 800, 16, 1)
    votes = replies(seats, code, failed)
    cells, flags, _ = review(seats, votes, 16, locked=True)
    return dict(description="Synthetic example only. Independent 5% skips.", seed=106603,
                result=analyze(cells, flags))


def csv_text(rows):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{v:.10f}" if isinstance(v, float) else v for k, v in row.items()})
    return buf.getvalue()


def dump(obj):
    return json.dumps(obj, indent=2, allow_nan=False) + "\n"


def example_display(value):
    """Limit only the worked example's printed precision, after inference."""
    if isinstance(value, dict):
        return {k: example_display(v) for k, v in value.items()}
    if isinstance(value, list):
        return [example_display(v) for v in value]
    return round(value, 12) if isinstance(value, float) else value


def evidence():
    checks = audit()
    with ProcessPoolExecutor(max_workers=4) as pool_workers:
        rows = list(pool_workers.map(simulate, range(len(GRID))))
    benchmarks = [planning(n, delta) for n in sorted({n for _, n, _ in GRID} |
                  {1396, 3140, 3892, 6852, 12560}) for delta in (.05, .10, .15)]
    return {"checks.json": dump(checks), "example.json": dump(example_display(example())),
            "planning.csv": csv_text(benchmarks),
            "trials.json": dump(dict(arms=ARMS, outcomes=OUTCOMES, designs=rows)),
            "power.csv": csv_text([summary(r) for r in rows]),
            "verdicts.csv": csv_text(verdicts(rows, checks))}

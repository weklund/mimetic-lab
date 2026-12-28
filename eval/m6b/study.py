"""M6b registered comparisons and evidence serialization."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from io import StringIO
from math import exp, sqrt

from . import choice, exact, loss, motives
from .common import BATCH, SEED, TRIALS, require

ALLOWANCE = F(22, 1000)


def decision(p, op, target, allowance=ALLOWANCE):
    require(op in (">=", "<="), "unknown comparison")
    slack = p-target if op == ">=" else target-p
    if slack >= allowance:
        return "reproduced"
    return "refuted" if slack < -allowance else "stated"


def verdicts(gates, rows):
    require(list(gates) == ["L789", "L790", "L791", "L792"], "incomplete gates")
    parts = [dict(claim=key, test="exact", count=1, denominator=1, value=1, rule="=",
                  target=1, allowance=0, status="reproduced") for key in gates]

    def check(i, name, num, op, pct, multiplier=1):
        p, target, pad = F(num, TRIALS), F(pct, 100), multiplier*ALLOWANCE
        parts.append(dict(claim=f"L{i}", test=name, count=num, denominator=TRIALS,
                          value=float(p), rule=op, target=float(target), allowance=float(pad),
                          status=decision(p, op, target, pad)))

    lost, choices, classifiers = rows
    losses = {(r["profile"], r["n"], r["half_points"], r["pattern"]): r["events"] for r in lost}
    rates = {(r["case"], r["n"]): r["events"] for r in choices}
    calls = {(r["panel"], r["n"], r["strength"], r["size"], r["rule"]): r["events"]
             for r in classifiers}
    require((len(losses), len(rates), len(calls)) == (155, 24, 112), "incomplete sweep")

    def powers(profile, n, step):
        return [losses[profile, n, step, name]["positive"] for name in loss.TILTS]

    check(793, "min coverage", min(v["coverage"] for v in losses.values()), ">=", 92)
    check(793, "max null positive", max(v["positive"] for k, v in losses.items()
                                       if k[0] == "null"), "<=", 6)
    check(794, "min independent 4800 0.5%", min(powers("independent", 4800, 1)), ">=", 80)
    check(795, "random 3200 1%", losses["independent", 3200, 2, "random"]["positive"], ">=", 70)
    check(796, "min varying 4800 1%", min(powers("varying", 4800, 2)), ">=", 80)
    check(797, "random 6880 2%", losses["independent", 6880, 4, "random"]["positive"], ">=", 80)
    check(798, "inflate minus attenuate 4800 3%",
          losses["independent", 4800, 6, "inflate"]["positive"]
          - losses["independent", 4800, 6, "attenuate"]["positive"], ">=", 40, 2)
    check(799, "naive null inflate 4%", losses["null", 4800, 8, "inflate"]["naive_positive"], ">=", 20)
    check(800, "max independent 4800 5%", max(powers("independent", 4800, 10)), "<=", 10)

    check(801, "max flat either", max(v["either"] for (c, _), v in rates.items() if c == "flat"), "<=", 8)
    for case, key, only in [("identity", "q", "identity_only"), ("willingness", "A", "naming_only")]:
        check(802, case+" positive", rates[case, 4800][key+"_positive"], ">=", 80)
        check(803, case+" with equivalence", rates[case, 6880][only], ">=", 80)
    check(804, "mixed both positive", rates["mixed", 12800]["both_positive"], ">=", 80)
    check(805, "salience signed", rates["salience", 12800]["S_positive"], ">=", 40)
    check(805, "salience conditional", rates["salience", 12800]["q_positive"], "<=", 5)
    check(806, "private drop only", rates["private_drop", 4800]["gap_without_visible"], ">=", 80)

    for i, panel, n, strength, size in ((807, "Singles", 400, 10, 5), (808, "Singles", 1600, 10, 5),
                                        (809, "Joint", 1600, 10, 6), (810, "Joint", 4800, 10, 6),
                                        (812, "Joint", 1600, 5, 6)):
        selected = [calls[panel, n, strength, size, rule] for rule in motives.RULES[:size]]
        label = f"{panel} {size} N{n} +{strength}"
        check(i, label+" min correct", min(v["correct"] for v in selected), ">=", 80)
        check(i, label+" max wrong", max(v["wrong"] for v in selected), "<=", 5)
    check(811, "R called M with five", calls["Singles", 1600, 10, 5, "R"]["M"], ">=", 80)
    check(811, "R unresolved with six", calls["Singles", 1600, 10, 6, "R"]["abstain"], ">=", 95)
    check(813, "F called M", calls["Joint", 4800, 10, 6, "F"]["M"], ">=", 90)
    for part in parts:
        statuses = {r["status"] for r in parts if r["claim"] == part["claim"]}
        part["verdict"] = next(v for v in ("refuted", "stated", "reproduced") if v in statuses)
    require({r["claim"] for r in parts} == {f"L{i}" for i in range(789, 814)}, "decision set")
    return sorted(parts, key=lambda r: r["claim"])


def csv_text(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{v:.10f}" if isinstance(v, float) else v for k, v in row.items()})
    return out.getvalue()


def summary(q, row):
    out = {k: v for k, v in row.items() if k not in ("events", "target", "missing", "outcomes")}
    if q == 1:
        law = loss.law(row["profile"], row["half_points"], row["pattern"])
        out.update({k:float(law[k]) for k in ("truth", "minimum", "maximum", "available", "crossing")})
        out["missing_share"] = sum(row["missing"])/(TRIALS*row["n"])
    if q == 3:
        out.update({k:"" for k in (*motives.RULES[:6], "abstain", "correct", "wrong")})
    for key, value in row["events"].items():
        out[key] = value/TRIALS
    for key in row["events"]:
        out[key+"_mcse"] = sqrt(out[key]*(1-out[key])/TRIALS)
    if q == 3:
        # Five-template panels have no R button. Leave both fields blank there.
        for k in (*motives.RULES[:6], "abstain", "correct", "wrong"):
            out.setdefault(k+"_mcse", "")
    return out


def run():
    gates = exact.audit()
    require(TRIALS % BATCH == 0 and 20000*exp(-2*TRIALS*float(ALLOWANCE)**2) < .01,
            "invalid Monte Carlo allowance")
    questions = ((loss.simulate, len(loss.PROFILES)), (choice.simulate, len(choice.GRID)),
                 (motives.simulate, len(motives.GRID)))
    with ProcessPoolExecutor(max_workers=4) as pool:
        tasks = [[pool.submit(fn, i) for i in range(n)] for fn, n in questions]
        rows = [[r for task in group for r in task.result()] for group in tasks]
    return gates, rows


def evidence():
    gates, rows = run()
    files = {"verdicts.csv": csv_text(verdicts(gates, rows))}
    exact_rows = gates["L789"].pop("laws")
    files["limits.csv"] = csv_text([dict(zip(("profile", "n", "half_points", "pattern", "minimum",
                                              "maximum", "available", "crossing"), r, strict=True))
                                    for r in exact_rows])
    files["exact.json"] = json.dumps(gates, indent=2, allow_nan=False)+"\n"
    require(sum(len(r["events"]) for group in rows for r in group) < 10000, "event cap")
    raw = []
    for q, (name, group) in enumerate(zip(("loss", "choice", "recovery"), rows), 1):
        for row in group:
            require(all(0 <= x <= TRIALS for x in row["events"].values()), "impossible count")
            raw.append(json.dumps(dict(question=q, seed=[SEED, q, row["index"]], trials=TRIALS,
                                       **row), allow_nan=False))
        files[name+".csv"] = csv_text([summary(q, r) for r in group])
    files["counts.jsonl"] = "\n".join(raw)+"\n"
    return files

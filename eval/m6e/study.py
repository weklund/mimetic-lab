"""M6e registered estimators, decisions and archive."""

from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from itertools import product
import json
from math import exp

from . import exact, holdout, tasks
from .common import BATCH, TRIALS, csv_bytes, require, summary
from .forecast import CANDIDATES

PAD = Q(42, 1000)


def decision(p, op, target, pad):
    require(op in (">=", "<="), "unknown comparison")
    slack = p-target if op == ">=" else target-p
    return "reproduced" if slack >= pad else "refuted" if slack < -pad else "stated"


def verdicts(gates, records):
    parts = []

    def add(key, name, count, n, op, target, pad, status):
        parts.append(dict(claim=key, test=name, count=count, denominator=n, value=count/n,
                          rule=op, target=float(target), allowance=float(pad), status=status))

    for key, ok in gates.items():
        add(key, "exact", int(ok), 1, "=", 1, 0, "reproduced" if ok else "refuted")
    data = {}
    for row in records:
        key = row["stage"], row["rule"], row["n"]
        if row["stage"] < 3:
            data[*key, "clean", "paired"] = row["events"]
        else:
            for a in row["analyses"]:
                data[*key, a["regime"], a["mode"]] = a["events"]
    require(len(data) == 402, "missing or duplicate analysis")

    def check(i, rule, n, event, op, pct, mode="paired", other=None):
        stage = 1 if i <= 860 else 2 if i <= 866 else 3
        num = data[stage, rule, n, "clean", mode][event]
        label = f"Q{stage} {rule} n{n} {event}"
        if mode != "paired":
            label += " "+mode
        if other:
            regime, alt, metric = other
            num -= data[stage, rule, n, regime, alt][metric]
            label += f" minus {regime} {alt} {metric}"
        target, pad = Q(pct, 100), PAD*(2 if other else 1)
        add(f"L{i}", label, num, TRIALS, op, target, pad, decision(Q(num, TRIALS), op, target, pad))

    check(856, "I", 400, "no_leverage", ">=", 95)
    check(857, "I", 1600, "gated", ">=", 70)
    check(858, "P", 6400, "gated", ">=", 80)
    check(859, "M", 6400, "raw", ">=", 40)
    check(859, "M", 6400, "gated", "<=", 8)
    check(860, "W", 6400, "no_leverage", ">=", 90)
    check(860, "F", 6400, "highlight", ">=", 90)
    check(863, "E", 1600, "booking_past", ">=", 80)
    check(863, "V", 1600, "booking_current", ">=", 80)
    check(864, "K", 1600, "booking_link", ">=", 70)
    check(865, "H", 6400, "link_both", ">=", 80)
    check(866, "B", 6400, "endpoints", ">=", 90)
    check(866, "B", 6400, "booking_link", "<=", 8)
    for r in CANDIDATES:
        check(869, r, 3200, "paired_accurate", ">=", 85)
        check(873, r, 12800, "correct", ">=", 80)
    check(870, "I", 12800, "paired_accurate", ">=", 80, other=("clean", "paired", "product_accurate"))
    for r in "IJ":
        check(871, r, 3200, "correct", ">=", 70)
        check(872, r, 12800, "correct", ">=", 90)
        check(872, r, 12800, "correct", "<=", 8, mode="marginal")
    for r in "UD":
        check(874, r, 12800, "wrong", ">=", 90)
    for r in "ZX":
        check(875, r, 12800, "empty", ">=", 80)
    check(876, "I", 12800, "correct", ">=", 40, other=("clean", "drift5", "correct"))
    check(876, "I", 12800, "correct", ">=", 20, other=("clean", "loss3", "correct"))
    check(877, "I", 12800, "correct", ">=", 50, other=("shared", "paired", "correct"))
    for part in parts:
        statuses = {r["status"] for r in parts if r["claim"] == part["claim"]}
        part["verdict"] = next(v for v in ("refuted", "stated", "reproduced") if v in statuses)
    require({r["claim"] for r in parts} == {f"L{i}" for i in range(854, 878)}, "decision set")
    return sorted(parts, key=lambda r: r["claim"])


def archive(records):
    cells, first, losses, audience = exact.task_tables()
    populations = exact.worlds()
    gates = exact.checks(first, losses, audience, populations)
    files = {"cells.csv": cells, "recording.csv": first, "loss.csv": losses, "audience.csv": audience,
             "population.csv": populations, "verdicts.csv": verdicts(gates, records),
             "first-power.csv": [], "audience-power.csv": [], "compatibility.csv": [], "errors.csv": []}
    means = 0
    for row in records:
        if row["stage"] < 3:
            name = "first-power.csv" if row["stage"] == 1 else "audience-power.csv"
            files[name].append(summary(row))
            means += len(row["events"])
            continue
        for a in row["analyses"]:
            events = a["events"]
            means += len(events)
            meta = dict(rule=row["rule"], n=row["n"], regime=a["regime"])
            files["compatibility.csv"].append(summary(dict(**meta, mode=a["mode"], events={
                k: v for k, v in events.items() if not k.endswith("_accurate")})))
            if a["mode"] == "paired":
                perf = dict(**meta)
                for method in ("paired", "product"):
                    perf[method+"_mean_max_error"] = a[method+"_error_sum"]/(row["n"]**2*TRIALS)
                    count = events.get(method+"_accurate")
                    perf[method+"_accurate"] = "" if count is None else count/TRIALS
                    perf[method+"_mcse"] = ("" if count is None else
                                            (count*(TRIALS-count)/TRIALS**3)**.5)
                files["errors.csv"].append(perf)
    require(means < 7000 and 14000*exp(-2*TRIALS*float(PAD)**2) < .01, "allowance")
    result = {name: csv_bytes(rows) for name, rows in files.items()}
    result["counts.jsonl"] = "".join(json.dumps(r, allow_nan=False)+"\n" for r in records).encode()
    return result


def evidence(controls):
    require(TRIALS % BATCH == 0, "partial batch")
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(tasks.simulate, stage, i, j)
                for stage, i, j in product((1, 2), range(7), range(3))]
        jobs += [pool.submit(holdout.simulate, i, j, controls)
                 for i, j in product(range(len(holdout.WORLDS)), range(3))]
        return archive([job.result() for job in jobs])

"""Archive all comparisons. Only the Lean build establishes L892."""

from concurrent.futures import ProcessPoolExecutor
import csv
from fractions import Fraction as Q
from io import StringIO
import json
from math import exp, sqrt

from .exact import tables
from .laws import JOBS, ROWS, SIZES, TRIALS, WORLDS, require
from .sample import simulate


def csv_bytes(rows):
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{v:.10f}" if isinstance(v, float) else v for k, v in row.items()})
    return output.getvalue().encode()


def decision(count, comparison, percent, difference=False):
    margin = Q(count, TRIALS)-Q(percent, 100)
    if comparison == "<=":
        margin = -margin
    allowance = Q(8 if difference else 4, 100)
    return ("reproduced" if margin >= allowance else "refuted" if margin < -allowance else "stated")


def ledger(records, gates):
    entries = []
    for key, passed in gates.items():
        entries.append(dict(claim=key, test="exact", count=int(passed), trials=1,
                            comparison="=", target=1, allowance=0,
                            result="reproduced" if passed else "refuted"))
    # Reference the separate, guarded Lean build. This entry is not a sampling verdict.
    entries.append(dict(claim="L892", test="Lean sharp and zero_iff", count="", trials="",
                        comparison="", target="", allowance="", result="proved-in-lean"))
    events = {(r["stage"], r["label"], r["total"] if r["stage"] != 1 else r["h"]): r["events"]
              for r in records}

    def test(i, label, n, event, pct, op=">=", stage=1, subtract=None):
        count = events[stage, label, n][event]
        text = f"{label} {event} {n} "+("per arm" if stage == 1 else "total")
        if subtract:
            s, k, e = subtract
            count -= events[s, k, n][e]
            text += f" minus {k} {e}"
        entries.append(dict(claim=f"L{i}", test=text, count=count, trials=TRIALS,
                            comparison=op, target=pct/100, allowance=.08 if subtract else .04,
                            result=decision(count, op, pct, subtract is not None)))

    test(879, "I", 400, "L_weak", 95)
    test(880, "I", 1600, "L_positive", 70)
    test(881, "I", 6400, "L_positive", 90)
    test(881, "A", 6400, "L_positive", 8, "<=")
    test(882, "A", 6400, "EL", 85)
    test(882, "I", 6400, "EL", 8, "<=")
    test(883, "A", 6400, "JR", 15)
    test(884, "P", 6400, "L_positive", 80)
    test(884, "W", 6400, "L_weak", 90)
    test(887, "G", 1600, "leak", 90)
    test(887, "A", 1600, "leak", 8, "<=")
    test(888, "G", 6400, "L_positive", 60)
    test(889, "A", 6400, "OL", 85)
    test(889, "D", 6400, "LF", 85)
    for rule in "IH":
        test(890, rule, 6400, "pair", 85)
    for rule in "AD":
        test(891, rule, 6400, "correct", 80)
    test(895, "base", 6400, "audience", 90, stage=3)
    test(895, "base", 6400, "L_positive", 8, "<=", 2)
    test(896, "base", 25600, "L_positive", 70, stage=2)
    for x, y in (("half", "mix"), ("mix", "half")):
        test(896, x, 25600, "L_positive", 10, "<=", 2, (2, y, "L_positive"))
    test(897, "source", 25600, "audience", 20, stage=3, subtract=(2, "source", "L_positive"))
    test(898, "one", 102400, "L_positive", 70, stage=2)
    test(898, "three", 102400, "L_positive", 8, "<=", 2)
    test(899, "joint", 102400, "audience", 80, stage=3)
    test(899, "unequal", 102400, "audience", 90, stage=3)
    for stage, event in ((2, "L_positive"), (3, "audience")):
        test(897, "zero", 25600, event, 8, "<=", stage)
        test(898+stage, "zero", 25600, event, 8, "<=", stage)
        for label in ("base", "outage", "source", "one", "unequal", "joint"):
            test(898+stage, label, 25600, event, 80, stage=stage)
    for part in entries:
        statuses = {e["result"] for e in entries if e["claim"] == part["claim"]}
        part["verdict"] = next(v for v in ("refuted", "stated", "proved-in-lean", "reproduced")
                               if v in statuses)
    require({e["claim"] for e in entries} == {f"L{i}" for i in range(878, 902)}, "claim coverage")
    return sorted(entries, key=lambda e: e["claim"])


def archive(records):
    files, gates = tables()
    rates, estimates = [], []
    for record, (stage, i, j) in zip(records, JOBS, strict=True):
        label = (WORLDS if stage == 1 else ROWS)[i]
        h = SIZES[j]*(4 if stage == 3 else 1)
        require(record["seed"] == [106660, stage, i, j] and record["stage"] == stage
                and record["label"] == label and record["h"] == h, "series order")
        require(all(sum(t) == TRIALS*h for t in record["totals"]), "arm totals")
        key = dict(stage=stage, label=label, per_arm=h, total=record["total"])
        for event, value in record["events"].items():
            p = value/TRIALS
            rates.append(dict(**key, event=event, count=value, trials=TRIALS,
                              rate=p, mcse=sqrt(p*(1-p)/TRIALS)))
        for contrast, summary in record["estimates"].items():
            estimates.append(dict(**key, contrast=contrast, **summary))
    require(len(rates) < 2000 and 4000*exp(-2*TRIALS*.04**2) < .01, "event allowance")
    files.update({"rates.csv": rates, "estimates.csv": estimates, "verdicts.csv": ledger(records, gates)})
    output = {name: csv_bytes(rows) for name, rows in files.items()}
    output["counts.jsonl"] = "".join(json.dumps(row, allow_nan=False)+"\n" for row in records).encode()
    return output


def run():
    with ProcessPoolExecutor(max_workers=4) as pool:
        return archive(list(pool.map(simulate, JOBS)))

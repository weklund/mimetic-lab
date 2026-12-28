"""Registered grid, exact predictions and reproducible evidence files."""

import json
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from pathlib import Path

from eval.i4.study import dump, table as csv_table

from .audit import audit
from .exact import balanced, recover
from .laws import (COUNTS, ERRORS, OVERLAP, PAIRS, algebra, contrast, disagreement,
                   distance_at, measured, require, table)


def designs():
    for a, b, arm in PAIRS:
        for m in COUNTS:
            for e in ERRORS:
                yield arm, m, e, e, "calibrated"
        for e in ERRORS:
            yield arm, 512, e, Q(0), "naive"
    for mode, assumed in (("calibrated", OVERLAP), ("naive", Q(0))):
        yield "C", 512, OVERLAP, assumed, mode


def solve(key):
    arm, m, e, assumed = key
    pair = next(p for p in PAIRS if p[2] == arm)
    return recover(pair, m, e, assumed)


def validate(curves):
    archive = Path(__file__).parents[1]/"i4"/"exact.json"
    baseline = {(r["arm"], r["n"]): Q(r["balanced"])
                for r in json.loads(archive.read_text())["augmented"] if r["view"] == "cue"}
    for a, b, arm in PAIRS:
        def accuracy(m, e):
            return balanced(curves[arm, m, e, e])

        for m in COUNTS:
            for i, e in enumerate(ERRORS):
                rows = curves[arm, m, e, e]
                require(accuracy(m, e) >= Q(1, 2), "optimal forced rule")
                if not m or e == Q(1, 2):
                    require(all(r.unresolved == 1 and r.force_primary == Q(1, 2)
                                for r in rows), "uninformative")
                if i:
                    require(accuracy(m, e) <= accuracy(m, ERRORS[i-1]), "noise ordering")
                if m in (128, 256, 512) and not e:
                    require(accuracy(m, e) == baseline[arm, m], "I4 baseline")
        for e in ERRORS:
            values = [accuracy(m, e) for m in COUNTS]
            require(values == sorted(values), "coverage ordering")
            require(values[-1] >= balanced(curves[arm, 512, e, 0]), "naive upper bound")
    require(curves["C", 512, OVERLAP, 0][0] == curves["C", 512, 0, 0][1],
            "same law, same naive outputs")


def verdicts(curves):
    rows = []

    def add(name, arm, value, bound, sense=">="):
        passed = value is not None and (value >= bound if sense == ">=" else value <= bound)
        rows.append(dict(claim=f"L{710+len(rows)}", test=name, arm=arm, value=value,
                         comparison=sense, threshold=bound,
                         status="reproduced" if passed else "refuted"))

    names = ("attenuation", "unknown error B", "unknown error C", "two reports")
    for name, result in zip(names, algebra(), strict=True):
        add(name, "", int(result), 1)

    for m, e in ((512, Q(1, 20)), (512, Q(1, 10)), (384, Q(0)), (384, Q(1, 20))):
        for arm in "BC":
            add(f"forced M={m} e={e}", arm, balanced(curves[arm, m, e, e]), Q(4, 5))
    for arm in "BC":
        clean = balanced(curves[arm, 256, 0, 0])
        noisy = balanced(curves[arm, 512, Q(3, 20), Q(3, 20)])
        add("clean minus noisy", arm, clean-noisy, Q(1, 50))
    for arm in "BC":
        calibrated = balanced(curves[arm, 512, Q(1, 5), Q(1, 5)])
        naive = balanced(curves[arm, 512, Q(1, 5), 0])
        add("calibrated minus naive", arm, calibrated-naive, Q(1, 20))
    for arm in "BC":
        rates = [r.among_calls(i) for i, r in enumerate(curves[arm, 512, Q(1, 10), Q(1, 10)])]
        add("worst conditional error", arm, None if None in rates else max(rates), Q(1, 10), "<=")
    for arm in "BC":
        add("naive confident copier under primary", arm,
            curves[arm, 512, Q(1, 5), 0][0].call_copier, Q(1, 5))
    require(len(rows) == 20, "claims")
    return rows


def laws():
    cells, metrics = {}, []
    for pair in PAIRS:
        a, b, arm = pair
        for e in (*ERRORS, OVERLAP):
            for rule in (a, b):
                for repeats in (1, 2):
                    cells[f"{rule}:{arm}:{e}:{repeats}"] = {
                        "".join(map(str, key)): p
                        for key, p in measured(rule, arm, e, repeats).items()}
                metrics.append(dict(arm=arm, rule=rule, error=e, tv=distance_at(pair, e),
                                    confirm=sum(table(rule, arm, e)[2:]),
                                    contrast=contrast(rule, arm, e),
                                    disagreement=disagreement(rule, arm, e)))
    return cells, metrics


def evidence():
    keys = list(dict.fromkeys(d[:4] for d in designs()))
    # Independent settings, in fixed order. Only the forward audit uses random draws.
    with ProcessPoolExecutor(max_workers=4) as pool:
        curves = dict(zip(keys, pool.map(solve, keys), strict=True))
    validate(curves)
    outputs = []
    for arm, m, e, assumed, mode in designs():
        rows = curves[arm, m, e, assumed]
        a, b, _ = next(p for p in PAIRS if p[2] == arm)
        for i, r in enumerate(rows):
            outputs.append(dict(arm=arm, measured=m, error=e, assumed=assumed, mode=mode,
                                truth=(a, b)[i], **r._asdict(), error_among_calls=r.among_calls(i),
                                balanced=balanced(rows)))
    cells, metrics = laws()
    decisions = verdicts(curves)
    exact = dict(cells=cells, metrics=metrics, outputs=outputs, verdicts=decisions)
    return {"exact.json": dump(exact), "channels.csv": csv_table(metrics),
            "recovery.csv": csv_table(outputs), "verdicts.csv": csv_table(decisions),
            "audit.json": dump(audit(curves))}

"""Registered paired contrasts, record checks and replayable evidence tables."""

from collections import Counter
import csv
import io
import json
from math import sqrt
from statistics import NormalDist, mean, stdev

from . import exact
from .model import CELLS, GRID, GUIDES, IDS, RULES, SCENES, SEEDS

MARGINS = {"L88": 5, "L89": 2, "L90": 2, "L91a": 5, "L91b": 5, "L91c": 5}
OUTCOMES = ("look_A", "perceive_A", "name_A", "name_C", "abstain")
ALLOWED = {look + obstacle + vote for look, obstacle in ("A-", "AA", "C-") for vote in "AC-"}
INDEX = {cell: i for i, cell in enumerate(CELLS)}


def contrasts(y):
    def interaction(rule, history="goal", access="blocked"):
        def gap(condition):
            i = INDEX[rule, history, condition, "A"]
            return y[i] - y[i+1]
        return gap(access) - gap("shared")

    m, l = interaction("M"), interaction("L")
    return dict(L88=m, L89=l, L90=m-l,
                L91a=interaction("F", "unrelated") - interaction("T", "unrelated"),
                L91b=interaction("T", "skill") - interaction("M", "skill"),
                L91c=interaction("D", access="outage") - interaction("M", access="outage"))


def unpack(raw):
    if len(raw) != 3*len(CELLS):
        raise ValueError("incomplete trace")
    cells = [raw[i:i+3] for i in range(0, len(raw), 3)]
    if not set(cells) <= ALLOWED:
        raise ValueError("invalid look, perception or nomination")
    for scene in SCENES:
        start = INDEX["O", *scene, "A"]
        if cells[start] != cells[start+1]:
            raise ValueError("source entered ordinary competition")
        if scene[0] == "neutral":
            if any(cells[INDEX[r, *scene, g]] != cells[start] for r in RULES for g in GUIDES):
                raise ValueError("neutral mismatch")
        if scene in (("goal", "shared"), ("goal", "blocked")):
            for g in GUIDES:
                if len({cells[INDEX[r, *scene, g]] for r in ("F", "T", "D", "M")}) != 1:
                    raise ValueError("primary equivalence broken")
    return cells


def interval(key, values, integrated, primary):
    n = len(values)
    point = 100 * mean(values)
    z = NormalDist().inv_cdf(1-.05/12 if primary else .975)
    se = 100 * stdev(values) / sqrt(n)
    lo, hi, label = None, None, "unresolved"
    if se:
        lo, hi = point-z*se, point+z*se
        if lo >= MARGINS[key]:
            label = "supported"
        elif hi < MARGINS[key]:
            label = "shortfall"
    # Round only for serialization and only after applying the registered margins.
    return dict(n=n, estimate=round(point, 9), integrated=round(float(100*integrated), 9),
                low=None if lo is None else round(lo, 9),
                high=None if hi is None else round(hi, 9), label=label)


def verdicts(intervals):
    result = {}
    for key in ("L88", "L89", "L90", "L91"):
        labels = [intervals[k]["label"] for k in MARGINS if k.startswith(key)]
        result[key] = ("refuted" if "shortfall" in labels else
                       "reproduced" if set(labels) == {"supported"} else "stated")
    return result


def cell_counts(tally):
    return {key: sum(n for trace, n in tally.items() if trace[i] == value)
            for key, (i, value) in zip(OUTCOMES, ((0, "A"), (1, "A"), (2, "A"),
                                                  (2, "C"), (2, "-")), strict=True)}


def reference(tallies, reverse, predictions):
    rows = []
    gaps = []
    for cell, tally in zip(CELLS, tallies, strict=True):
        counts = cell_counts(tally)
        if sum(counts[k] for k in OUTCOMES[2:]) != len(SEEDS):
            raise ValueError("nomination denominator")
        rates = {k: round(float(p), 10) for k, p in predictions[cell].items()}
        rows.append(dict(cell=cell, counts=counts, probabilities=rates))
    for rule in RULES:
        for history, access in SCENES:
            if access == "shared":
                continue
            def gap(level):
                i = INDEX[rule, history, level, "A"]
                return 100*(rows[i]["counts"]["name_A"] - rows[i+1]["counts"]["name_A"])/len(SEEDS)
            a, b = gap("shared"), gap(access)
            gaps.append(dict(rule=rule, history=history, access=access,
                             shared=round(a, 9), loss=round(b, 9), interaction=round(b-a, 9)))
    return dict(cells=rows, gaps_pp=gaps,
                reverse=dict(counts=dict(name_B=reverse["B"], name_C=reverse["C"],
                                         abstain=reverse["-"]),
                             probabilities={k: round(float(v), 10) for k, v in exact.reverse_rates().items()}))


def render(records):
    ledger = io.StringIO()
    writer = csv.writer(ledger, lineterminator="\n")
    writer.writerow(("seed", "setting", *MARGINS))
    values = {k: {j: [] for j in MARGINS} for k in GRID}
    tallies, reverse = [Counter() for _ in CELLS], Counter()
    for seed, r in zip(SEEDS, records, strict=True):
        if (seed != r["seed"] or tuple(r["ids"]) != IDS[(seed-SEEDS.start) % 6]
                or len(r["flags"]) != 6 or not set(r["flags"]) <= {0, 1}
                or len(r["draws"]) != 3 or not all(0 <= u < 1 for u in r["draws"])
                or r["reverse"] not in ("B", "C", "-") or r["traces"].keys() != GRID.keys()):
            raise ValueError(f"bad block {seed}")
        reverse[r["reverse"]] += 1
        for name in GRID:
            cells = unpack(r["traces"][name])
            if name == "reference":
                for tally, trace in zip(tallies, cells, strict=True):
                    tally[trace] += 1
            row = contrasts([c[2] == "A" for c in cells])
            writer.writerow((seed, name, *(row[k] for k in MARGINS)))
            for key in MARGINS:
                values[name][key].append(row[key])

    panels = {}
    for name, settings in GRID.items():
        predictions = exact.integrate(settings)
        expected = contrasts([predictions[c]["name_A"] for c in CELLS])
        primary = name == "reference"
        panels[name] = {k: interval(k, v, expected[k], primary) for k, v in values[name].items()}
        if primary:
            details = reference(tallies, reverse, predictions)
    results = dict(blocks=len(SEEDS), joint_observations_per_setting=len(SEEDS)*len(CELLS),
                   verdicts=verdicts(panels["reference"]), panels=panels, reference=details)
    return {"contrasts.csv": ledger.getvalue(),
            "results.json": json.dumps(results, indent=2, allow_nan=False)+"\n"}

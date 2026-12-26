"""Reduce archived trees independently of the policy functions."""

import csv
import io
import json
from itertools import product
from math import fsum

from .model import BALLOTS, GAINS, RULES, SCHEDULES, bridge

# Conditions on one row are conjunctive. Margins are in points.
PRIMARY = {
    "L92": ("M F", 5), "L93": ("M", 10), "L94": ("Q", 10),
    "L95": ("S", 15), "L96": ("A", 20), "L97": ("K", 25),
    "L98": ("I", 20), "L99": ("M K I", 5), "L100": ("M", 5),
}
CEILINGS = {"L93": "path_error", "L97": "private_error"}
PATHS = {"".join(p) for p in product(BALLOTS, repeat=4)}
PREFIXES = {p[:n] for p in PATHS for n in range(4)}


def check_probability(values):
    if not (all(0 < x < 1 for x in values) and abs(fsum(values) - 1) < 1e-12):
        raise ValueError("invalid distribution")


def target(path):
    for turn in (3, 4):
        for name in "AC":
            if path[:turn].count(name) == 3:
                return name + str(turn)
    return "none"


def summarize(row):
    """Private quantities use the joint prefix and signal law, public ones the leaves."""
    nodes, paths = row["nodes"], row["paths"]
    if nodes.keys() != PREFIXES or paths.keys() != PATHS or nodes[""][0] != [1, 1]:
        raise ValueError("incomplete ballot tree")
    for masses in zip(*paths.values(), strict=True):
        check_probability(masses)
    leaves = {path: (a + c) / 2 for path, (a, c) in paths.items()}
    turn = [[0.] * 5 for _ in range(4)]
    for prefix, (masses, a, c) in nodes.items():
        for values in (a, c):
            check_probability(values[2:])
            if not all(0 < p < 1 for p in values[:2]):
                raise ValueError("invalid inclination")
        for i, m in enumerate(masses):
            # H=A weights signals 2:1. H=C weights them 1:2. Both H have prior .5.
            wa, wc = (1 + (i == 0)) / 3, (1 + (i == 1)) / 3
            for j, (x, y) in enumerate(zip(a, c, strict=True)):
                conditional = wa * x + wc * y
                turn[len(prefix)][j] += .5 * m * conditional
                if j >= 2:
                    child = prefix + BALLOTS[j-2]
                    actual = paths[child] if len(child) == 4 else nodes[child][0]
                    if abs(actual[i] - m * conditional) > 1e-12:
                        raise ValueError("inconsistent branch mass")

    out = {}
    for i, values in enumerate(turn, start=1):
        check_probability(values[2:])
        for key, p in zip(("before", "after", "A", "C", "abstain"), values, strict=True):
            out[f"{key}{i}"] = p
    for key in ("before", "after", "A", "C", "abstain"):
        out[key] = fsum(out[f"{key}{i}"] for i in range(1, 5)) / 4
    for name in ("A3", "A4", "C3", "C4", "none"):
        out["first_" + name] = fsum(p for path, p in leaves.items() if target(path) == name)
    for name in "AC":
        out["quorum_" + name] = out[f"first_{name}3"] + out[f"first_{name}4"]
        out["all_" + name] = leaves[name * 4]
    check_probability([out["quorum_A"], out["quorum_C"], out["first_none"]])
    return out, leaves


def mix(openings, weights):
    check_probability(weights)
    return {k: fsum(w * row[k] for w, row in zip(weights, openings, strict=True))
            for k in openings[0]}


def contrasts(table, path_error, feedback=None):
    """All rules face the same comparisons. K is the L93 reference for each."""
    def gap(pattern, field="A"):
        return table[pattern.format("A")][field] - table[pattern.format("C")][field]

    def source(history):
        return gap("source:" + history + ":{}:blocked") - gap("source:" + history + ":{}:shared")

    def recognition(k):
        return gap(f"act:{{}}:common:{k}") - gap(f"act:{{}}:individual:{k}")

    def crowd(field):
        return gap("crowd:{}:named", field) - gap("crowd:{}:secret", field)

    values = {
        "L92": source("goal") - source("unrelated"),
        "L93": table["open:A"]["after"] - table["K"]["after"],
        "L94": recognition(4) - recognition(1),
        "L95": table["rank:A"]["A"] - table["rank:copy"]["A"],
        "L96": gap("ally:{}:0.5") - gap("ally:{}:2"),
        "L97": crowd("A"),
        "L98": gap("witness:{}:independent", "after") - gap("witness:{}:copies", "after"),
        "L100": gap("bridge:{}"),
    }
    if feedback is not None:
        values["L99"] = feedback
    return {**{k: 100 * v for k, v in values.items()},
            "path_error": path_error, "private_error": abs(crowd("after"))}


def decide(reference):
    decisions = {}
    for claim, (rules, margin) in PRIMARY.items():
        components = {}
        for rule in rules.split():
            values = reference[rule]
            estimate = values[claim]
            if abs(estimate - margin) <= 1e-8:
                raise ArithmeticError("high precision margin audit required")
            component = dict(points=estimate, margin=margin)
            passed = estimate >= margin
            if claim in CEILINGS:
                error = values[CEILINGS[claim]]
                if 1e-12 <= error <= 1e-8:
                    raise ArithmeticError("high precision equality audit required")
                passed = passed and error <= 1e-10
                component.update(discrepancy=error, ceiling=1e-10)
            components[rule] = dict(**component, passed=passed)
        status = "reproduced" if all(c["passed"] for c in components.values()) else "refuted"
        decisions[claim] = dict(status=status, components=components)
    return decisions

def csv_text(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{v:.12g}" if isinstance(v, float) else v for k, v in row.items()})
    return out.getvalue()


def render(records):
    tables, opening_paths = {}, {}
    for row in records:
        key = row["rule"], row["gain"], row["schedule"]
        world = row["world"]
        summary, leaves = summarize(row)
        tables.setdefault(key, {})[world] = summary
        if world == "open:A":
            opening_paths[key] = leaves

    outcomes, comparisons, reference = [], [], {}
    for (rule, gain, schedule), table in tables.items():
        labels = dict(rule=rule, gain=gain, schedule=schedule)
        for guide in "AC":
            table["bridge:" + guide] = mix([table["open:" + b] for b in BALLOTS], bridge(guide))
        for world, summary in table.items():
            outcomes.append(dict(**labels, world=world, **summary))

        baseline = tables["K", gain, schedule]["open:A"]
        paths = opening_paths[rule, gain, schedule]
        other = opening_paths["K", gain, schedule]
        error = max(abs(p - other[k]) for k, p in paths.items())
        feedback = None
        if schedule == "sequential":
            same_time = tables[rule, gain, "simultaneous"]["open:A"]
            feedback = table["open:A"]["quorum_A"] - same_time["quorum_A"]
        values = contrasts(dict(table, K=baseline), error, feedback)
        comparisons.append(dict(**labels, **values))
        if gain == 1 and schedule == "sequential":
            reference[rule] = values

    if len(tables) != len(RULES) * len(GAINS) * len(SCHEDULES):
        raise ValueError("incomplete design")
    results = dict(decisions=decide(reference), bridge={g: bridge(g) for g in "AC"})
    return {"results.json": json.dumps(results, indent=2, allow_nan=False) + "\n",
            "outcomes.csv": csv_text(outcomes), "contrasts.csv": csv_text(comparisons)}

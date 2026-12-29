"""Enumerate observational records once and evaluate all registered verification plans."""

from collections import Counter, defaultdict
import csv
from itertools import product
from math import inf
from pathlib import Path

from eval.m6j import model as prior

from .ledger import Ledger
from .model import MENUS, SETTINGS, TARGETS, Questions, observations, targets, universe
from .solver import Solver, canonical, grouped
from .stress import faults, stress

ROOT = Path(__file__).resolve().parent
MODES = ("flags", "total")


def legacy_keys():
    keys = set()
    for w in prior.worlds():
        kind = {"Q1": "F", "Q2": "M", "Q3": "C"}[w.question]
        key = w.shape, w.report, w.truth, w.actual, kind
        if key in keys:
            raise ValueError("duplicate M6j world")
        keys.add(key)
    return keys


def counterparts(shape, report, worlds, questions, ledger, counts):
    """Pair before masking, then expand over identical masks and selection settings."""
    by_flags = defaultdict(list)
    copies = (2 ** sum(shape)) * len(SETTINGS)
    for i, w in enumerate(worlds):
        if w.kind == "C" or (w.kind == "F" and prior.disagreements(w.x, report)):
            by_flags[w.x].append(i)
            counts[w.kind] += copies
    for x, members in by_flags.items():
        edges = prior.disagreements(x, report)
        context = dict(shape=shape, report=report, x=x)
        paired = len(members) == 2 and {worlds[i].kind for i in members} == {"F", "C"}
        ledger.check(943, paired and len(edges) == 1, context)
        if paired and len(edges) == 1:
            a, b = members
            difference = questions.answers[a] ^ questions.answers[b]
            identical = not (difference & ~questions.identity)
            unique = difference & questions.identity == 1 << questions.edges.index(edges[0])
            counts["same_dates"] += copies * identical
            counts["one_id"] += copies * unique
            ledger.check(943, identical and unique, context)


def check_branches(state, worlds, menus, questions, labels, ledger, record):
    kinds, scores = labels["class"], labels["score"]
    base_scores = {scores[i] for i in state}
    for members in grouped(questions.answers, state, menus["I"]).values():
        possible = {kinds[i] for i in members}
        ledger.check(944, not possible.intersection(("F", "M")) or len(possible) == 1,
                     record, members=members)
        truth = worlds[members[0]].truth
        if possible == {"N", "C"} and "clean_or_change" not in ledger.examples:
            ledger.witness("clean_or_change", record, truth=truth)
        if (len(base_scores) > 1 and len({scores[i] for i in members}) == 1
                and "favorable_identity" not in ledger.examples):
            ledger.witness("favorable_identity", record, truth=truth,
                           before=sorted(base_scores), after=scores[members[0]])
    if not record["report"] and any(kinds[i] == "M" for i in state):
        for members in grouped(questions.answers, state, menus["D"]).values():
            if all(kinds[i] != "M" for i in members) and "miss_ruled_out" not in ledger.examples:
                ledger.witness("miss_ruled_out", record, x=worlds[members[0]].x)


def check_costs(record, costs, ledger):
    for target in ("score", "sign"):
        identity = costs["I", target]
        ledger.check(945, identity in ((0, 0), (inf, inf)), record, target=target)
        ledger.check(946, max(costs["D", target]) < inf, record, target=target)
    if record["total"] is None and all(x is None for x in record["seen"]):
        size = sum(h for h, w in zip(record["shape"], record["weights"]) if w)
        for menu in ("B", "D"):
            ledger.check(946, costs[menu, "score"] == (size, size), record, menu=menu)
    if record["report"]:
        ledger.check(947, costs["D", "class"] == (inf, inf), record)
    ledger.check(948, max(costs["B", "joint"]) < inf, record)
    if (costs["I", "class"][0] == costs["D", "class"][0] == inf
            and costs["B", "class"][0] < inf and "need_both" not in ledger.examples):
        ledger.witness("need_both", record, combined=costs["B", "class"])


class Experiment:
    def __init__(self):
        self.ledger = Ledger()
        self.keys = set()
        self.pairs = Counter()
        self.grid = defaultdict(Counter)
        self.hist = defaultdict(Counter)
        self.errors = defaultdict(Counter)

    def report(self, shape, report):
        worlds = tuple(universe(shape, report))
        q = Questions(shape, worlds)
        counterparts(shape, report, worlds, q, self.ledger, self.pairs)
        for w in worlds:
            if w.kind != "N":
                self.keys.add((shape, report, w.truth, w.x, w.kind))
        # Share solver work between settings inducing the same target partition.
        settings, solvers = [], {}
        for y, weights in SETTINGS:
            labels = targets(shape, worlds, y, weights)
            engines = {}
            for name, values in labels.items():
                partition = canonical(values)
                if partition not in solvers:
                    solvers[partition] = Solver(q.answers, partition)
                engines[name] = solvers[partition]
            settings.append((y, weights, labels, engines))

        for seen, total, state in observations(shape, worlds):
            base = dict(shape=shape, report=report, seen=seen, total=total)
            projected = {worlds[i].x for i in state}
            expected = prior.reconstruct(shape, report, seen, total).change
            self.ledger.check(942, projected == expected, base)
            if not state:
                continue
            mode = "flags" if total is None else "total"
            grid = self.grid[mode]
            grid["records"] += len(settings)
            grid["worlds"] += len(state) * len(settings)
            for i in state:
                grid[worlds[i].kind] += len(settings)
            menus = q.menus(seen)
            if None not in seen and len(edges := prior.disagreements(seen, report)) == 1:
                bit = 1 << q.edges.index(edges[0])
                groups = grouped(q.answers, state, bit)
                self.ledger.check(943, len(groups) == 2 and all(
                    {worlds[i].kind for i in members} == ({"C"} if answer else {"F"})
                    for answer, members in groups.items()), base)
            flips = {menu: tuple(faults(state, mask, q.answers)) for menu, mask in menus.items()}
            for y, weights, labels, engines in settings:
                record = dict(**base, selected=y, weights=weights)
                check_branches(state, worlds, menus, q, labels, self.ledger, record)
                costs = {}
                for menu, mask in menus.items():
                    self.errors[mode, menu].update(
                        stress(flips[menu], menu, labels, worlds, q, self.ledger, record))
                    for name, solver in engines.items():
                        fixed, adaptive = costs[menu, name] = solver.costs(state, mask)
                        self.tally(mode, menu, name, fixed, adaptive, record)
                        key = "adaptive_" + name
                        if (adaptive < fixed and menu == "B" and name in ("class", "joint")
                                and key not in self.ledger.examples):
                            self.ledger.witness(key, record, fixed=fixed, adaptive=adaptive,
                                                policy=solver.tree(state, mask, q, labels[name]))
                check_costs(record, costs, self.ledger)
        for solver in solvers.values():
            solver.replay()

    def tally(self, mode, menu, name, fixed, adaptive, record):
        self.ledger.check(950, adaptive <= fixed, record, menu=menu, target=name)
        row = self.hist[mode, menu, name]
        for strategy, value in (("fixed", fixed), ("adaptive", adaptive)):
            row[strategy, value] += 1
        row["saved"] += adaptive < fixed

    def budgets(self):
        for mode, menu, target in product(MODES, MENUS, TARGETS):
            hist = self.hist[mode, menu, target]
            for strategy in ("fixed", "adaptive"):
                cells = {f"n{i}": hist[strategy, i] for i in range(9)}
                cells["never"] = hist[strategy, inf]
                if sum(cells.values()) != self.grid[mode]["records"]:
                    raise ValueError("histogram coverage")
                if mode == "flags" and menu == "B" and target in ("class", "joint"):
                    high = max(k for k in (*range(9), inf) if hist[strategy, k])
                    self.ledger.check(949, high == (6 if target == "class" else 8),
                                      dict(target=target, strategy=strategy, high=str(high)))
                yield dict(mode=mode, menu=menu, target=target, plan=strategy, **cells,
                           saved=hist["saved"] if strategy == "adaptive" else "-")

    def results(self):
        old = legacy_keys()
        self.ledger.check(942, old == self.keys, dict(first_difference=sorted(old ^ self.keys)[:1]))
        with (ROOT.parent / "m6j/counterparts.csv").open(encoding="utf-8", newline="") as f:
            archived, = csv.DictReader(f)
        if tuple(int(archived[k]) for k in ("discordant_q1", "switches_q3", "q1_only",
                                           "q3_only")) != (10848, 10848, 0, 0):
            raise ValueError("M6j pairing archive changed")
        self.ledger.check(943, self.pairs["C"] == self.pairs["F"] == 10848, dict(self.pairs))
        outputs = {
            "coverage.csv": [dict(mode=m, **{k: self.grid[m][k] for k in
                             ("records", "worlds", "N", "F", "M", "C")}) for m in MODES],
            "pairs.csv": [dict(mode=m, **self.pairs) for m in MODES],
            "budgets.csv": list(self.budgets()),
        }
        fields = ("trials", "contradictions", "wrong_class", "wrong_score", "reversals",
                  "lost", "safe_class", "safe_score", "safe_joint")
        rows = []
        for mode, menu in product(MODES, MENUS):
            c = self.errors[mode, menu]
            if not c["trials"]:
                raise ValueError("missing stress cases")
            rows.append(dict(mode=mode, menu=menu, **{k: c[k] for k in fields}))
        outputs["errors.csv"] = rows
        outputs["verdicts.csv"], examples = self.ledger.finish()
        return outputs, examples


def evaluate():
    experiment = Experiment()
    for shape in product((1, 2), repeat=2):
        for report in prior.matchings(shape):
            experiment.report(shape, report)
    return experiment.results()

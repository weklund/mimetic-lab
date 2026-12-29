"""Exhaustive M6j decisions and archives. All input records are artificial."""

import csv
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from .model import (MODES, QUESTIONS, UNIT, cases, direction, disagreements,
                    score, shared_flags, width)

ROOT = Path(__file__).resolve().parent


def rational(x):
    return str(Fraction(x, UNIT))


def describe(case, r):
    world = case.world
    name = world.question
    repair = {"Q1": r.families.drop, "Q2": r.families.add_one, "Q3": r.families.change}[name]
    return dict(question=name, mode=r.mode, sizes=world.shape, truth=world.truth,
                report=world.report, edge=world.edge, actual_flags=world.actual,
                selected=case.selected, weights=[str(Fraction(w, 6)) for w in case.weights],
                observed=case.seen, total=r.total, actual_score=rational(r.actual),
                reference_scores=list(map(rational, sorted(r.target))),
                reported_scores=list(map(rational, sorted(r.reported))),
                corrected_scores=list(map(rational, sorted(case.scores(repair)))))


class Decisions:
    """Keep the first witness in generator order and one example per failed check."""

    def __init__(self):
        self.errors = Counter()
        self.failures = {}
        self.examples = {}
        self.checked = Counter()

    def require(self, claim, ok, label, case=None, result=None):
        self.checked[claim] += 1
        if not ok:
            self.errors[claim] += 1
            key = f"L{claim} {label}"
            if key not in self.failures:
                self.failures[key] = describe(case, result) if case else label

    def witness(self, claim, label, ok, case, result, paired=None):
        key = f"L{claim} {label}"
        if ok and key not in self.examples:
            self.examples[key] = describe(case, result)
            if paired is not None:
                self.examples[key]["with_total"] = describe(case, paired)

    def finish(self):
        required = [(930, "interior loss"), (933, "interior gain"), (935, "confirmed narrowing")]
        for mode in MODES:
            for claim in (931, 936):
                required.extend([(claim, mode + " reversal"), (claim, mode + " contradiction")])
            required.extend([(934, mode + " wider"), (934, mode + " lost sign"),
                             (937, mode + " wider")])
        for q in ("Q1", "Q3"):
            required.extend([(940, q + " diagnosed"), (940, q + " induced")])
        for claim, label in required:
            self.require(claim, f"L{claim} {label}" in self.examples, "missing " + label)
        if set(self.checked) != set(range(930, 942)):
            raise ValueError("incomplete decision coverage")
        return [dict(claim=f"L{i}", status="refuted" if self.errors[i] else "reproduced",
                     errors=self.errors[i]) for i in range(930, 942)]


def assess(case, r, decisions, stats, controls, repairs):
    world = case.world
    q, mode, x = world.question, r.mode, world.actual
    f, z, ref = r.families, r.reported, r.target
    free = r.total is None and all(v is None for v in case.seen)
    full = None not in case.seen
    discordant = bool(disagreements(x, world.report))
    narrower = bool(z) and width(z) < width(ref)
    wider = bool(z) and width(z) > width(ref)
    outside = bool(z) and not min(z) <= r.actual <= max(z)
    stats[q, mode].update(cases=1, empty=not z, flag_loss=x not in f.stable,
                          outside=outside, gap=r.gap, narrower=narrower, wider=wider,
                          reversed=r.reversal, lost_sign=r.lost)
    if (not z) + outside + r.gap != int(r.actual not in z):
        raise ValueError("score loss categories must partition exclusions")

    def require(claim, ok, label):
        decisions.require(claim, ok, label, case, r)

    def witness(claim, label, ok):
        decisions.witness(claim, label, ok, case, r)

    def repair(name, vectors):
        values = case.scores(vectors)
        repairs[q, mode, name].update(cases=1, covered=r.actual in values, recovered_empty=not z,
                                     wider=bool(z) and width(values) > width(z),
                                     narrower=bool(z) and width(values) < width(z),
                                     strict=direction(values) in (-1, 1))
        return values

    require(938, f.drop == f.change and case.scores(f.drop) == case.scores(f.change),
            "one dropped link versus one changing flag")
    if free:
        same = bool(z) and min(z) == min(ref) and max(z) == max(ref)
        controls[q, "none"].update(cases=1, empty=not z, true_score=r.actual in z,
                                   changed_endpoints=not same, reversed=r.reversal)
        require(939, not r.reversal, "unobserved reversal")
        require({"Q1": 930, "Q2": 933, "Q3": 937}[q], same, "unobserved endpoints")
    if full:
        controls[q, "full " + mode].update(
            cases=1, empty=not z, true_score=r.actual in z,
            changed_endpoints=z != ref, reversed=r.reversal)
        require(939, not z if discordant else z == {r.actual}, "complete observations")
    if q == "Q1":
        require(930, f.stable <= r.reference and z <= ref, "false match inclusion")
        witness(930, "interior loss", free and r.gap)
        require(931, discordant or x in f.stable, "agreeing assignment")
        corrected = repair("optional deletion", f.drop)
        require(932, r.reference <= f.drop and ref <= corrected and r.actual in corrected
                and (not z or min(corrected) <= min(z) <= max(z) <= max(corrected)),
                "false match repair")
    elif q == "Q2":
        require(933, r.reference <= f.stable and ref <= z and r.actual in z,
                "missed link inclusion")
        witness(933, "interior gain", free and ref < z and min(ref) == min(z)
                and max(ref) == max(z))
        require(934, (not direction(z) or direction(z) == direction(ref)) and not r.reversal,
                "new direction")
        witness(934, mode + " wider", wider)
        witness(934, mode + " lost sign", r.lost)
        repair("optional addition", f.add_optional)
        confirmed = repair("required addition", f.add_one)
        require(935, f.add_optional == f.stable and x in f.add_one <= f.stable
                and r.actual in confirmed, "missing link repairs")
        witness(935, "confirmed narrowing", bool(confirmed) and width(confirmed) < width(z))
    else:
        require(936, f.stable <= r.reference and z <= ref, "stable subset")
        corrected = repair("optional change", f.change)
        require(937, x in f.change and r.actual in corrected, "change repair")
        witness(937, mode + " wider", narrower)
    if q in ("Q1", "Q3"):
        claim = 931 if q == "Q1" else 936
        witness(claim, mode + " reversal", r.reversal)
        witness(claim, mode + " contradiction", not z)


def earlier_example():
    """Compare both archived fixtures directly, keeping the L906 order of bits."""
    with (ROOT.parent / "m6g/completions.csv").open(encoding="utf-8", newline="") as f:
        old = list(csv.DictReader(f))
    with (ROOT.parent / "m6i/examples.csv").open(encoding="utf-8", newline="") as f:
        prior = {r["case"]: r for r in csv.DictReader(f)}
    scores = {}
    for name, links in (("L906", ()), ("L906 linked", ((0, 1),))):
        scores[name] = {x: Fraction(score((1, 1), (1, 0), (3, 3), x), UNIT)
                        for x in shared_flags((1, 1), links)}
        values = scores[name].values()
        row = prior[name]
        identities = {"".join(p for p, bit in zip("AB", x) if bit) or "-"
                      for x in scores[name]}
        if links:
            identities = {"A" if x[0] else "-" for x in scores[name]}
        if (set(row["assignments"].split()) != identities
                or (min(values), max(values), max(values)-min(values)) !=
                tuple(Fraction(row[k]) for k in ("lower", "upper", "width"))):
            return False
    table = {(int(r["unselected_first"]), int(r["unselected_second"])): Fraction(r["excess"])
             for r in old}
    return (len(old) == 4 and table == scores["L906"]
            and table[0, 1] == table[1, 0] == 0
            and set(table.values()) == {Fraction(-1, 4), 0, Fraction(1, 4)}
            and set(scores["L906 linked"].values()) == {Fraction(-1, 4), Fraction(1, 4)})


def rows(data, names):
    return [dict(zip(names, key, strict=True), **counts) for key, counts in sorted(data.items())]


def evaluate():
    d = Decisions()
    stats, controls, repairs, paired = (defaultdict(Counter) for _ in range(4))
    counterparts = {q: Counter() for q in ("Q1", "Q3")}
    for case in cases():
        world = case.world
        q = world.question
        flags, total = (case.assess(mode) for mode in MODES)
        for r in (flags, total):
            assess(case, r, d, stats, controls, repairs)
        if not total.families.stable <= flags.families.stable:
            raise ValueError("a total added an assignment")
        if q == "Q3" or (q == "Q1" and disagreements(world.actual, world.report)):
            # The key identifies a pair of records covering both disclosure modes.
            key = (world.shape, world.report, world.edge, world.actual, case.seen,
                   case.selected, case.weights)
            counterparts[q][key] += 1
        if q in ("Q1", "Q3"):
            diagnosed = flags.reversal and not total.reported
            induced = bool(flags.reported) and not flags.reversal and total.reversal
            paired[q,].update(cases=1, reversed_before=flags.reversal,
                              diagnosed=diagnosed, induced=induced,
                              reversed_after=total.reversal)
            d.witness(940, q + " diagnosed", diagnosed, case, flags, total)
            d.witness(940, q + " induced", induced, case, flags, total)
    first, third = counterparts.values()
    d.require(938, first == third and set(first.values()) == {1}, "counterpart bijection")
    d.require(941, earlier_example(), "L906 or linked pair mismatch")
    for q, n in zip(QUESTIONS, (21696, 10848, 10848), strict=True):
        if any(stats[q, mode]["cases"] != n for mode in MODES):
            raise ValueError(f"incomplete grid for {q}")
    outputs = {
        "outcomes.csv": rows(stats, ("question", "mode")),
        "controls.csv": rows(controls, ("question", "evidence")),
        "repairs.csv": rows(repairs, ("question", "mode", "repair")),
        "totals.csv": rows(paired, ("question",)),
        "counterparts.csv": [dict(discordant_q1=len(first), switches_q3=len(third),
                                  q1_only=len(first.keys() - third.keys()),
                                  q3_only=len(third.keys() - first.keys()))],
        "verdicts.csv": d.finish(),
    }
    return outputs, dict(witnesses=d.examples, failures=d.failures)

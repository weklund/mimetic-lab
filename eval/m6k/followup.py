"""Descriptive analyses requested after review. No inputs to the registered verdicts."""

from collections import Counter
from itertools import product

from eval.m6j.model import matchings

from .exact import MODES
from .model import SETTINGS, Questions, observations, targets, universe
from .solver import grouped
from .stress import faults


def records(state, menus, answers, labels):
    """Count one record per setting, even when several identity answers help."""
    groups = {m: grouped(answers, state, mask).values() for m, mask in menus.items()}
    kinds, scores = labels["class"], labels["score"]
    resolved = {m: all(len({kinds[i] for i in g}) == 1 for g in cells)
                for m, cells in groups.items()}
    both = resolved["B"] and not resolved["I"] and not resolved["D"]
    clean_change = {"N", "C"} <= {kinds[i] for i in state}
    if both != clean_change:
        raise ValueError("two-source criterion failed for a record")

    counts = Counter(records=1, both=both, clean_change=clean_change)
    if len({scores[i] for i in state}) > 1:
        wins = sum(len({scores[i] for i in g}) == 1 for g in groups["I"])
        counts.update(ambiguous=1, favorable=wins > 0, branches=wins,
                      guaranteed=wins == len(groups["I"]))
    return counts


def joint_errors(trials, identity, labels):
    """Classify each full audit once by corrupted question and joint outcome."""
    outcomes = {"identity": Counter(), "marker": Counter()}
    for actual, bit, exact, _ in trials:
        row = outcomes["identity" if bit & identity else "marker"]
        row["trials"] += 1
        if not exact:
            row["contradictions"] += 1
            continue
        # A complete set of consistent answers fixes both the matching and flags.
        inferred, = exact
        wrong_class = labels["class"][inferred] != labels["class"][actual]
        wrong_score = labels["score"][inferred] != labels["score"][actual]
        if wrong_class:
            row["both_wrong" if wrong_score else "class_only"] += 1
        else:
            row["score_only" if wrong_score else "neither_wrong"] += 1
    return outcomes


def followup(registered):
    counts = {mode: Counter() for mode in MODES}
    errors = {(m, q): Counter() for m in MODES for q in ("identity", "marker")}
    for shape in product((1, 2), repeat=2):
        for report in matchings(shape):
            worlds = tuple(universe(shape, report))
            q = Questions(shape, worlds)
            settings = [targets(shape, worlds, *setting) for setting in SETTINGS]
            for seen, total, state in observations(shape, worlds):
                if not state:
                    continue
                mode = "flags" if total is None else "total"
                menus = q.menus(seen)
                flips = tuple(faults(state, menus["B"], q.answers))
                for labels in settings:
                    counts[mode].update(records(state, menus, q.answers, labels))
                    for source, result in joint_errors(flips, q.identity, labels).items():
                        errors[mode, source].update(result)

    for row in registered["coverage.csv"]:
        if counts[row["mode"]]["records"] != row["records"]:
            raise ValueError("record count differs from coverage")
    for row in registered["errors.csv"]:
        if row["menu"] != "B":
            continue
        mode = row["mode"]
        c = errors[mode, "identity"] + errors[mode, "marker"]
        if (c["trials"] != row["trials"] or c["contradictions"] != row["contradictions"]
                or c["class_only"] + c["both_wrong"] != row["wrong_class"]
                or c["score_only"] + c["both_wrong"] != row["wrong_score"]):
            raise ValueError("joint outcomes differ from registered error margins")

    fields = ("records", "ambiguous", "favorable", "branches", "guaranteed", "both", "clean_change")
    outcomes = ("trials", "contradictions", "neither_wrong", "class_only", "score_only", "both_wrong")
    counts["pooled"] = sum(counts.values(), Counter())
    return {
        "opportunities.csv": [dict(mode=m, **{k: c[k] for k in fields})
                              for m, c in counts.items()],
        "joint_errors.csv": [dict(mode=m, flipped=q, **{k: c[k] for k in outcomes})
                             for (m, q), c in errors.items()],
    }

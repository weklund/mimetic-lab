"""C2 controls, independent inference check, archive integrity and scoring."""

import gzip
from itertools import product
import json
from math import prod, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from .__main__ import ARCHIVE, ROOT, records
from .followups import followups
from .model import (BALLOTS, GAINS, RULES, SCHEDULES, WORLDS, World, bridge,
                    enumerate_world, grid, shifts, tree)
from .score import PRIMARY, decide, summarize, target


def direct_information(w, gain, schedule):
    """Sum over complete signal histories, without the simulator's mass recursion.

    Construct a response table in order of prefix length. Use odds throughout.
    A row holds the two signal-specific vectors of private ratings and ballots.
    """
    originals = {"independent": 3, "copies": 1}.get(w.panel, 0)
    panel_odds = 2 ** (w.side * originals)
    policy, likelihoods = {}, {}
    for n in range(5):
        for history in product("AC-", repeat=n):
            prefix = "".join(history)
            mass = []
            for truth in (1, -1):
                probabilities = []
                for signals in product((1, -1), repeat=n):
                    prior = 2 ** signals.count(truth) / 3 ** n
                    choices = prod(policy[prefix[:i]][s]["AC-".index(prefix[i]) + 2]
                                   for i, s in enumerate(signals))
                    probabilities.append(prior * choices)
                mass.append(sum(probabilities))
            likelihoods[prefix] = mass
            if n == 4:
                continue
            odds = panel_odds
            if schedule == "sequential":
                odds *= mass[0] / mass[1]
            policy[prefix] = {}
            for signal in (1, -1):
                prior = 2 ** (w.act + signal)
                posterior = prior * odds ** gain
                # Multiply the three weights by sqrt(posterior).
                total = posterior + 1 + 2 * sqrt(posterior)
                policy[prefix][signal] = [
                    prior / (1 + prior), posterior / (1 + posterior),
                    posterior / total, 1 / total, 2 * sqrt(posterior) / total]
    return likelihoods, policy


class ControlTests(unittest.TestCase):
    def test_full_design(self):
        self.assertEqual(len(WORLDS), 38)
        self.assertEqual(len(set(grid())), 2250)
        self.assertEqual(len(list(grid())), 2250)
        self.assertEqual(len(RULES), 10)

    def test_information_against_signal_histories(self):
        for rule, world, g, mode in grid():
            if rule != "I":
                continue
            record = tree(rule, world, g, mode)
            likelihoods, policy = direct_information(WORLDS[world], g, mode)
            for prefix, expected in likelihoods.items():
                if len(prefix) == 4:
                    actual = record["paths"][prefix]
                else:
                    actual, *responses = record["nodes"][prefix]
                    for signal, values in zip((1, -1), responses, strict=True):
                        for x, y in zip(policy[prefix][signal], values, strict=True):
                            self.assertAlmostEqual(x, y, places=12)
                for x, y in zip(actual, expected, strict=True):
                    self.assertAlmostEqual(x, y, places=12)

    def test_silent_simultaneous_baseline(self):
        for g in GAINS:
            baseline = tree("O", "open:-", g, "simultaneous")
            for r in RULES:
                result = tree(r, "open:-", g, "simultaneous")
                self.assertEqual(result["nodes"], baseline["nodes"])
                self.assertEqual(result["paths"], baseline["paths"])

    def test_registered_calibration_has_status_exception(self):
        # The registration predicts equal scores in error. Preserve 2r, all
        # assigned inputs and the original failure. See c2.md for the audit.
        for g in GAINS:
            law = {r: tree(r, "calibration", g, "simultaneous")["paths"] for r in RULES}
            for r in ("K", "Q", "A", "F", "MK", "QK"):
                self.assertEqual(law[r], law["M"])
            self.assertEqual(law["O"], law["I"])
            self.assertNotEqual(law["O"], law["M"])
            self.assertGreater(law["S"]["AAAA"][0], law["M"]["AAAA"][0])
            self.assertEqual(shifts("S", WORLDS["calibration"], "", [1, 1]), (0, 2))

    def test_supplementary_two_unit_calibration(self):
        # Post hoc. A random panel for A and B naming C give net support +2.
        # Keep every coefficient and the simultaneous schedule unchanged.
        w = World(opening="C", panel="random", side=1, act=1, split=4,
                  rise=1, ally=-1, cost=2)
        for g in GAINS:
            law = {r: enumerate_world(r, "supplement", w, g, "simultaneous")["paths"]
                   for r in RULES}
            for r in ("K", "Q", "S", "A", "F", "MK", "QK"):
                self.assertEqual(law[r], law["M"])
            self.assertEqual(law["O"], law["I"])
            self.assertNotEqual(law["O"], law["M"])

    def test_opening_mirror(self):
        swap = str.maketrans("AC", "CA")
        for rule, gain, mode in product(RULES, GAINS, SCHEDULES):
            a, c = (tree(rule, "open:" + side, gain, mode)["paths"] for side in "AC")
            for path in a:
                for x, y in zip(a[path], reversed(c[path.translate(swap)])):
                    self.assertAlmostEqual(x, y, places=13)

    def test_private_invariance(self):
        for rule, world, g, mode in grid():
            if rule in ("O", "Q", "S", "A", "K", "QK"):
                for mass, a, c in tree(rule, world, g, mode)["nodes"].values():
                    self.assertEqual(a[0], a[1])
                    self.assertEqual(c[0], c[1])

    def test_interventions_only_enter_declared_channels(self):
        def delta(rule, scenario):
            return shifts(rule, WORLDS[scenario], "AC-", [1, 1])
        for r in RULES:
            self.assertEqual(delta(r, "rank:copy"), delta(r, "rank:neither"))
            self.assertEqual(delta(r, "source:goal:A:shared"), delta(r, "source:goal:C:shared"))
            if r != "I":
                self.assertEqual(delta(r, "witness:A:independent"), delta(r, "witness:A:copies"))
        self.assertEqual(delta("M", "source:unrelated:A:blocked"), (1, 0))
        self.assertEqual(delta("M", "source:goal:A:blocked"), delta("F", "source:unrelated:A:blocked"))
        self.assertEqual(delta("Q", "act:C:common:4"), (0, -2))
        self.assertEqual(delta("Q", "act:C:individual:4"), (0, 0))
        self.assertEqual(delta("A", "ally:C:0.5"), (0, .5))
        self.assertEqual(delta("S", "rank:C"), (0, -2))
        self.assertEqual(delta("K", "crowd:A:secret"), (0, 0))
        self.assertEqual(delta("K", "crowd:A:named"), (0, 4))
        self.assertEqual(delta("I", "crowd:A:named"), (0, 0))
        self.assertEqual(delta("QK", "conflict:named"), (0, 1))
        self.assertEqual(delta("MK", "open:A"), (.5, .5))

    def test_bridge_preserves_c1_abstentions(self):
        for guide, numerators in (("A", (41, 9, 54)), ("C", (20, 12, 72))):
            for actual, count in zip(bridge(guide), numerators, strict=True):
                self.assertAlmostEqual(actual, count / 104)

    def test_first_target_includes_late_decisions(self):
        for path in map("".join, product(BALLOTS, repeat=4)):
            name = max("AC", key=path.count)
            if path.count(name) < 3:
                self.assertEqual(target(path), "none")
            else:
                positions = [i for i, c in enumerate(path, start=1) if c == name]
                self.assertEqual(target(path), name + str(positions[2]))

class EvidenceTests(unittest.TestCase):
    def test_exploratory_comparisons_from_leaves(self):
        result = followups()
        self.assertEqual(result, json.loads((ROOT / "followups.json").read_text()))
        self.assertEqual(result["matched"], 27)
        self.assertEqual(result["bridge_points"]["M"], result["bridge_points"]["K"])
        self.assertEqual(result["bridge_points"]["I"], 0)

    def test_archive_coverage_and_denominators(self):
        for row in records(ROOT, False):
            values, leaves = summarize(row)
            for b, key in zip(BALLOTS, ("A", "C", "abstain")):
                expected = sum(path.count(b) * p for path, p in leaves.items()) / 4
                self.assertAlmostEqual(expected, values[key])
            self.assertAlmostEqual(values["quorum_A"],
                                   sum(p for path, p in leaves.items() if path.count("A") >= 3))
            if row["schedule"] == "simultaneous":
                for i in range(2, 5):
                    self.assertAlmostEqual(values["A1"], values[f"A{i}"])

    def test_corrupted_trees_rejected(self):
        row = tree(*next(grid()))
        row["paths"].pop("A--C")
        with self.assertRaises(ValueError):
            summarize(row)
        row = tree(*next(grid()))
        row["nodes"]["A-"][0][1] *= 2
        with self.assertRaises(ValueError):
            summarize(row)

    def test_replay_rejects_changed_inclination(self):
        row = tree(*next(grid()))
        row["nodes"][""][1][1] += .01
        with TemporaryDirectory() as d:
            with gzip.open(Path(d) / ARCHIVE, "wt") as f:
                f.write(json.dumps(row) + "\n")
            with self.assertRaisesRegex(ValueError, "replay mismatch"):
                next(records(Path(d), True))

    def test_registered_components_and_precision_guard(self):
        ref = {r: dict({k: v + 1 for k, (_, v) in PRIMARY.items()},
                       path_error=0, private_error=0) for r in RULES}
        self.assertTrue(all(d["status"] == "reproduced" for d in decide(ref).values()))
        ref["F"]["L92"] = 0
        ref["I"]["L99"] = 0
        ref["K"]["private_error"] = .1
        ref["M"]["path_error"] = .1
        refuted = {k for k, d in decide(ref).items() if d["status"] == "refuted"}
        self.assertEqual(refuted, {"L92", "L93", "L97", "L99"})
        ref["M"]["L100"] = 5 + 1e-9
        with self.assertRaises(ArithmeticError):
            decide(ref)
        ref["M"].update(L100=6, path_error=1e-10)
        with self.assertRaises(ArithmeticError):
            decide(ref)

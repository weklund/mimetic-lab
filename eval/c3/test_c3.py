"""Test blinding, likelihoods, agreement with C2, controls and decision logic."""

from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from .design import ALIGNED, BASE, GRAPHS, LABELS, PATHS, PROBES, START, VIEWS
from .generate import GENERATORS, N, assignment, rows
from .likelihood import classify, law, probability
from .predict import decode, project
from .score import component, decisions, open_key, wilson


def direct(rule, scene, graph, gain, path, bits):
    """Independent check using C2 responses and explicit joint signal histories."""
    table = [rows(rule, scene, gain, path[start:i]) for i, start in enumerate(START[graph])]
    total = 0
    for signals in product((0, 1), repeat=4):
        prior = sum(2**signals.count(h) for h in (0, 1)) / (2 * 3**4)
        mass = prior
        for i, s in enumerate(signals):
            before, after, *votes = table[i][s]
            mass *= votes["AC-".index(path[i])]
            if bits:
                for p, bit in zip((before, after), bits[2*i:2*i+2]):
                    a = .1 + .8*p
                    mass *= a if bit == "1" else 1-a
        total += mass
    return total


class RecoveryTests(unittest.TestCase):
    def test_calibration_is_disjoint(self):
        self.assertFalse(set(ALIGNED) & set(BASE + PROBES))
        self.assertNotIn("complete", GRAPHS)
        self.assertEqual(len(set(BASE + PROBES)), 8)
        self.assertEqual(len(set(START.values())), 3)
        self.assertEqual(set(GENERATORS) - set(LABELS), {"U"})

    def test_paths_tallies_and_reports(self):
        for scene, graph, rule in product(BASE + PROBES, GRAPHS, LABELS):
            model = law(rule, scene, graph, 1)
            self.assertAlmostEqual(model.path.sum(), 1.)
            self.assertTrue(np.all(model.path > 0))
            # Marginalizing all 256 private patterns recovers each ballot path.
            summed = model.joint.sum(axis=2).prod(axis=1).mean(axis=1)
            np.testing.assert_allclose(summed, model.path, rtol=1e-12)
            tally = np.zeros(25)
            for i, path in enumerate(PATHS):
                tally[5*path.count("A") + path.count("C")] += direct(
                    rule, scene, graph, 1, path, "")
            np.testing.assert_allclose(tally, model.tally, atol=1e-13)

    def test_direct_summation_with_measurements(self):
        for scene, graph, rule, gain in product(BASE + PROBES, GRAPHS, LABELS, (.5, 1., 1.5)):
            model = law(rule, scene, graph, gain)
            for path, bits in (("A-C-", "10100111"), ("CCAA", "00110100"), ("----", "10011100")):
                p = probability(model, "D", np.array([decode(path + bits)]))[0]
                self.assertAlmostEqual(p, direct(rule, scene, graph, gain, path, bits), places=13)

    def test_visible_order_controls(self):
        for graph, scene, gain in product(GRAPHS, BASE, (.5, 1., 1.5)):
            for a, b in zip(law("M", scene, graph, gain), law("F", scene, graph, gain)):
                np.testing.assert_array_equal(a, b)
        self.assertFalse(np.array_equal(law("M", PROBES[0], "pairs", 1).path,
                                        law("F", PROBES[0], "pairs", 1).path))

    def test_calibration_paths(self):
        for scene, rule, gain in product(ALIGNED, LABELS, (.5, 1., 1.5)):
            model = law(rule, scene, "complete", gain)
            for i, path in enumerate(PATHS):
                self.assertAlmostEqual(model.path[i],
                                       direct(rule, scene, "complete", gain, path, ""), places=13)

    def test_projection_hides_unassigned_outcomes(self):
        a = np.array([[decode("AC--10101010")]*36])
        b = a.copy()
        b[:, :24, 1:] = 3
        b[:, 24:, :] = 0
        for view in ("T", "S"):
            np.testing.assert_array_equal(project(a, view), project(b, view))
        b = a.copy()
        b[:, :24, 0] = PATHS.index("--CA")
        np.testing.assert_array_equal(project(a, "T"), project(b, "T"))
        self.assertFalse(np.array_equal(project(a, "S"), project(b, "S")))
        for view in VIEWS:
            b = a.copy()
            start = 24 if view in ("T", "S", "P") else 12
            b[:, start:start+12] = 0
            np.testing.assert_array_equal(project(a, view), project(b, view))
            self.assertEqual(project(a, view).shape, (1, 24, 5 if view in ("P", "D") else 1))

    def test_likelihood_threshold_and_permutation(self):
        scores = np.zeros((3, 10))
        scores[0, 1] = scores[0, 2] = 100
        scores[1, 4] = 30
        scores[2, 1] = 2
        self.assertEqual(list(classify(scores)), ["?", "S", "?"])
        self.assertEqual(list(classify(scores[::-1])), ["?", "S", "?"])

    def test_answer_key_grid_and_tamper(self):
        keys = assignment(1)
        self.assertEqual(len(set(k[1:] for k in keys)), 4*len(GENERATORS)*N)
        self.assertEqual(sorted(k[0] for k in keys), list(range(len(keys))))
        with TemporaryDirectory() as d:
            path = Path(d)
            (path / "commitment.txt").write_text("invalid")
            (path / "key").write_text("{}")
            with self.assertRaisesRegex(ValueError, "commitment"):
                open_key(path, path / "key")

    def test_interval_decisions(self):
        self.assertEqual(component(0, [-3, 3], -3, 3)["status"], "reproduced")
        self.assertEqual(component(4, [3, 5], -3, 3)["status"], "stated")
        self.assertEqual(component(4, [3.1, 5], -3, 3)["status"], "refuted")
        self.assertEqual(component(0, None, -3, 3)["status"], "stated")
        self.assertGreater(wilson(0, N)[1], 0)
        self.assertLess(wilson(1, N)[0], 1)

    def test_omitted_and_unresolved_count_in_denominator(self):
        cases = {("reference", graph, r, i): ["?"]*4 + [r if r != "U" else "M"]
                 for graph, r, i in product(GRAPHS, GENERATORS, range(N))}
        results = decisions(cases)
        self.assertEqual(sum(len(x["components"]) for x in results.values()), 19)
        self.assertEqual(results["L107"]["status"], "refuted")
        self.assertEqual(results["L108"]["status"], "refuted")
        self.assertEqual(results["L101"]["status"], "stated")
        self.assertEqual(results["L105"]["status"], "reproduced")

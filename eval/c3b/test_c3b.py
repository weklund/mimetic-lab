"""Controls for generation, masked inference, exact paths and score accounting."""

from dataclasses import replace
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

import numpy as np

from eval.c2.model import tree
from eval.c3.generate import group
from eval.c3.design import GRAPHS, PATHS, START
from .__main__ import matches
from .design import ALL, BLOCKS, HISTORY, LABELS, SCHEDULE, SOCIAL
from .direct import ONE, SILENT, enumerate_group
from .generate import (ROOT, TRUTHS, REPS, SETTINGS, STREAMS, check_destination,
                       rows, sample, stream, write)
from .predict import M, F, UNKNOWN, classify, joint_table, predict, project
from .score import decisions, wilson


def signal_sum(rule, scene, graph, path, bits):
    """Explicit 16 histories using the simulator, independently of observer tables."""
    history = [rows(rule, scene, 1., path[start:i]) for i, start in enumerate(START[graph])]
    total = 0.
    for signals in product((0, 1), repeat=4):
        prior = (2**signals.count(0) + 2**signals.count(1)) / 162
        mass = prior
        for i, s in enumerate(signals):
            before, after, *votes = history[i][s]
            mass *= votes["AC-".index(path[i])]
            if bits is not None:
                for p, bit in zip((before, after), bits[i*2:i*2+2]):
                    a = .1 + .8*p
                    mass *= a if bit == "1" else 1-a
        total += mass
    return total


class ContagionTests(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(len(SCHEDULE), 288)
        self.assertEqual([len(block) for block in BLOCKS.values()], [24]*3)
        self.assertEqual(len(HISTORY), 16)
        self.assertEqual(len(set(ALL)), 32)
        self.assertEqual(set(TRUTHS)-set(LABELS), {"W"})
        self.assertIn("U", LABELS)
        self.assertIn("R", LABELS)

    def test_mirror_and_silence(self):
        swap = str.maketrans("AC", "CA")
        for rule in TRUTHS:
            for dose, named in product((1, 4), (True, False)):
                a, c = [enumerate_group(rule, SOCIAL[s, dose, named])[1] for s in "AC"]
                for path in PATHS:
                    self.assertAlmostEqual(a[path], c[path.translate(swap)], places=13)
            p = enumerate_group(rule, SILENT)[1]
            for path in PATHS:
                self.assertAlmostEqual(p[path], p[path.translate(swap)], places=13)

    def test_silent_observer(self):
        for rule in LABELS:
            _, paths = enumerate_group(rule, SILENT)
            law = joint_table(rule, SILENT, "complete")
            np.testing.assert_allclose(law.sum(axis=1), [paths[p] for p in PATHS],
                                       atol=1e-14, rtol=0)
            for g in GRAPHS:
                table = joint_table(rule, SILENT, g)
                for p in PATHS:
                    i = PATHS.index(p)
                    self.assertAlmostEqual(table[i].sum(),
                                           signal_sum(rule, SILENT, g, p, None), places=13)
                    self.assertAlmostEqual(table[i, 85],
                                           signal_sum(rule, SILENT, g, p, "01010101"), places=13)
            with self.assertRaises(ValueError):
                joint_table(rule, replace(SILENT, opening="?"), "pairs")

    def test_c2_identity(self):
        archived = tree("M", "open:A", 1, "sequential")["paths"]
        actual = enumerate_group("R", ONE)[1]
        for path, mass in actual.items():
            self.assertEqual(mass, sum(archived[path])/2)

    def test_lead_dose_and_history(self):
        for w in SOCIAL.values():
            for g in GRAPHS:
                original = joint_table("R", w, g)
                for r in ("M", "F"):
                    np.testing.assert_array_equal(original, joint_table(r, w, g))
        high = SOCIAL["A", 4, True]
        for g in GRAPHS:
            np.testing.assert_array_equal(joint_table("I", ONE, g), joint_table("I", high, g))
        for r in ("I", "U", "O"):
            self.assertEqual(rows(r, ONE, 1, ""), rows(r, high, 1, ""))
        self.assertGreater(rows("R", high, 1, "")[1][1], rows("U", high, 1, "")[1][1])
        for r in ("R", "U", "W"):
            self.assertEqual(rows(r, ONE, 1, ""), rows(r, SOCIAL["A", 1, False], 1, ""))

    def test_direct_signal_likelihoods(self):
        for graph, rule, w in product(GRAPHS, LABELS, ALL):
            law = joint_table(rule, w, graph)
            self.assertAlmostEqual(law.sum(), 1., places=12)
            for path, bits in (("A-C-", "00110110"), ("CCAA", "11001011"), ("----", "10101010")):
                i = PATHS.index(path)
                self.assertAlmostEqual(law[i].sum(), signal_sum(rule, w, graph, path, None), places=13)
                self.assertAlmostEqual(law[i, int(bits, 2)],
                                       signal_sum(rule, w, graph, path, bits), places=13)

    def test_local_prefix_only(self):
        # The third voter in pairs has no visible predecessor.
        for r in LABELS:
            a = joint_table(r, ONE, "pairs").sum(axis=1)
            c = joint_table(r, ONE, "complete").sum(axis=1)
            if r in ("R", "U", "I", "K"):
                self.assertGreater(np.max(np.abs(a-c)), 1e-8)

    @patch("eval.c3b.generate.REPS", 1)
    def test_packed_sample_matches_scalar(self):
        # Fixture only. Reuse the C3 scalar random draw order with C3b policies.
        with patch("eval.c3.generate.rows", rows):
            for i, (condition, graph, rule) in enumerate(STREAMS):
                rng = stream(42, i)
                expected = [GRAPHS.index(graph)]
                for scene in SCHEDULE:
                    g = group(rng, rule, scene, graph, *SETTINGS[condition])
                    expected.extend((PATHS.index(g[:4]), int(g[4:], 2)))
                np.testing.assert_array_equal(sample(i, 42)[0], expected)

    def test_nested_budget_prefixes(self):
        codes = np.zeros((1, 288), dtype=int)
        codes[0, 24:48] = 1
        codes[0, 48:96] = 2
        scores = np.zeros((3, len(LABELS)))
        scores[0, M], scores[1, F], scores[2, M] = 1, 2, 1
        out = predict(codes, dict.fromkeys(ALL, scores))
        np.testing.assert_array_equal(out[0, :, :, 0], [[M, F, M], [M]*3, [M]*3])

    def test_masking(self):
        data = np.array([[[80, 255], [0, 1]]], dtype=np.uint8)
        np.testing.assert_array_equal(project(data, 1), [[20735, 1]])
        np.testing.assert_array_equal(project(data, 0), [[80, 0]])

    def test_cutoffs_and_restricted_choice(self):
        scores = np.full((4, len(LABELS)), -100.)
        scores[:, M] = 0
        scores[:, F] = [0, -1e-12, -1., -2.]
        expected = [[UNKNOWN]*5, [UNKNOWN]*5, [UNKNOWN, M, M, M, M], [M]*5]
        np.testing.assert_array_equal(classify(scores), expected)
        np.testing.assert_array_equal(classify(scores - 1000), expected)

    def test_budget_and_paired_blocks(self):
        # Construct deterministic case labels, with correlated views.
        calls = np.full((2, 2, len(TRUTHS), REPS, 3, 3, 2, 5), UNKNOWN, dtype=np.uint8)
        calls[0, :, M, :REPS//2, 2, 2, 1, 0] = M
        calls[0, :, F, :REPS//4, 2, 0, 1, 3] = M
        d = decisions(calls)
        self.assertEqual(sum(map(len, d.values())), 13)
        self.assertEqual(d["L113"]["M"]["estimate"], 50)
        self.assertEqual(d["L114"]["focal"]["estimate"], 12.5)
        self.assertEqual(d["L115"]["F_as_M"]["estimate"], 25)
        self.assertEqual(d["L118"]["focal"]["status"], "stated")
        self.assertGreater(wilson(np.zeros(REPS))[1], 0)

    def test_safeguards(self):
        with TemporaryDirectory() as temp, patch("eval.c3b.generate.randbits") as draw:
            path = Path(temp)
            directory = path / "data"
            directory.mkdir()
            with self.assertRaises(ValueError):
                check_destination(directory, ROOT.parent / "answer")
            (directory / "calls.bin.gz").write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                write(directory, path / "key")
            draw.assert_not_called()
            self.assertFalse((path / "key").exists())
        self.assertFalse(matches({"status": "stated"}, {"status": "refuted"}))
        self.assertTrue(matches({"interval": [1.]}, {"interval": [1.+1e-14]}))
        self.assertFalse(matches({"estimate": 1.}, {"estimate": 1.+1e-14}))

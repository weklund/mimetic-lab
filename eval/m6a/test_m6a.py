"""Rehearsal tests. All fixtures are artificial and use separate streams."""

from fractions import Fraction
from math import sqrt
import unittest

import numpy as np

from .__main__ import preview
from .analysis import analyze, contrast, critical, interval_summary
from .checks import audit, planning
from .design import ARMS, Reply, assign, first_reader, pool, review, screen
from .simulation import BATCH, EVENTS, GRID, TRIALS, ballots, truth
from .study import decision, example, example_display, summary, verdicts


class Protocol(unittest.TestCase):
    def test_diff_preview(self):
        self.assertEqual(preview(["a", "b"], 3), "a\nb")
        text = preview(["x"*1800, "tail"])
        self.assertEqual(text, "x"*1800 + "\n[Diff truncated after 1800 of 1805 characters]")

    def test_gates(self):
        gates = audit()
        self.assertEqual(gates["L775"]["preview"], 960)
        self.assertEqual(len(gates["L776"]["replay_cases"]), 14)
        self.assertEqual(gates["L777"]["extrema"]["gap"], [-.125, .375])
        self.assertLess(gates["L778"]["simultaneous_risk_bound"], .01)

    def test_balance_sampling_and_reuse(self):
        for k in (8, 16, 32):
            sources = pool(10)
            seats = assign(4*k, k, 123, sources)
            self.assertEqual(len(set(s.reader for s in seats)), 4)
            self.assertEqual(len(set(s.observer for s in seats)), 4*k)
            self.assertTrue(all(dict(sources)[s.reader] == s.target for s in seats))
            self.assertEqual(seats, assign(4*k, k, 123, sources))
            self.assertNotEqual(seats, assign(4*k, k, 124, sources))
        with self.assertRaises(ValueError):
            assign(3892, 16, 123, pool(122))
        with self.assertRaises(ValueError):
            assign(64, 16, 123, [s for s in pool(10) if s[1] != "B"])

    def test_audience_precedes_reveal(self):
        seats = assign(32, 8, 2, pool(2))
        ph, ps, vh, vs = [screen(seats[i]) for i in range(0, 8, 2)]
        reader = first_reader("A")
        self.assertNotIn("nomination", reader)
        for key in ("case", "question", "choices", "controls"):
            self.assertEqual(reader[key], ph[key])
        self.assertEqual([k for k in ph if ph[k] != ps[k]], ["nomination"])
        self.assertEqual([k for k in ps if ps[k] != vs[k]], ["audience"])
        self.assertEqual([k for k in vh if vh[k] != vs[k]], ["nomination"])
        self.assertLess(list(ph).index("audience"), list(ph).index("nomination"))
        self.assertEqual(screen(seats[2], failed_display=True)["nomination"],
                         screen(seats[10], failed_display=True)["nomination"])
        with self.assertRaises(ValueError):
            screen(seats[0], failed_display=True)

    def test_confidential_answers_never_change_preview(self):
        seats = assign(64, 16, 42, pool(2))
        def preview(answer):
            votes = {s.observer: Reply(answer if s.arm[0] == "P" else "B") for s in seats}
            return review(seats, votes, 16, locked=True)[2]
        self.assertEqual(preview("A"), preview("withdraw"))
        self.assertEqual(len(preview("A")), 32)
        self.assertTrue(all(r["choice"] == "B" for r in preview("A")))


class Inference(unittest.TestCase):
    def test_hand_computed_blocks(self):
        # D = 0, 0.25, 0.5, 0.75 across four independent blocks.
        counts = np.zeros((4, 4), dtype=int)
        counts[:, 3] = range(4)
        lo, hi, low, high = contrast(counts, counts*0, 4, "gap")
        self.assertEqual((lo, hi), (.375, .375))
        half = 3.182446305*sqrt(.3125/3)/2
        self.assertAlmostEqual(low, .375-half)
        self.assertAlmostEqual(high, .375+half)
        self.assertAlmostEqual(critical(399, .95), 1.9659273, places=5)

    def test_zero_variance_and_undefined_naive(self):
        cells = np.zeros((2, 2, 4, 5), dtype=int)
        cells[..., 2] = 2
        flags = np.zeros(4, dtype=int)
        out = analyze(cells, flags)
        self.assertEqual(out["private90"], [-1., 1.])
        self.assertFalse(out["equivalent"])
        self.assertEqual(out["effects"]["gap"]["lower95"], -2.)
        self.assertEqual(out["effects"]["gap"]["upper95"], 2.)
        cells[:, :, 3, :] = [0, 0, 0, 0, 2]
        out = analyze(cells, flags)
        self.assertIsNone(out["naive"])
        self.assertIsNone(out["effects"]["gap"]["point"])
        self.assertEqual(out["effects"]["private"]["point"], 0.)

    def test_malformed_counts(self):
        cells = np.zeros((2, 2, 4, 5), dtype=int)
        cells[..., 0] = 2
        for invalid in (cells[:1], cells.astype(float), -cells):
            with self.assertRaises(ValueError):
                analyze(invalid, np.zeros(4, dtype=int))
        with self.assertRaises(ValueError):
            analyze(cells, np.array([1, 0, 0, 0]))
        cells[0, 0, 0, 0] -= 1
        with self.assertRaises(ValueError):
            analyze(cells, np.zeros(4, dtype=int))

    def test_strict_boundaries_and_reverse(self):
        self.assertEqual(interval_summary((0., 0., -1., 0.))["direction"], "unresolved")
        self.assertEqual(interval_summary((0., 0., 0., 1.))["direction"], "unresolved")
        target = np.array([[0, 3, 0, 0], [0, 4, 0, 0]]*8)
        result = contrast(target, 0*target, 4, "gap")
        self.assertEqual(interval_summary(result)["direction"], "negative")
        self.assertEqual(result[0], -.875)

    def test_worked_example_precision(self):
        # Reference endpoints from the unrounded worked example at f593445.
        raw = example()["result"]
        reference = [-.20426433413690176, .09991805946808466,
                     -.07086914481455936, .25426433413690175,
                     -.10904227868602312, .3928669086888469,
                     -.18643059507139892, .08282772253517409,
                     .15568925371227593, .018866686119124648, .2925118213054272]
        actual = [raw["effects"][which][key] for which in ("private", "visible", "gap")
                  for key in ("lower95", "upper95")]
        actual.extend(raw["private90"])
        actual.extend(raw["naive"][key] for key in ("point", "lower95", "upper95"))
        error = max(abs(a-b) for a, b in zip(actual, reference, strict=True))
        print(f"Worked example max absolute deviation from f593445 before display: {error:.3g}")
        self.assertLess(error, 1e-14)
        self.assertEqual(example_display(actual), example_display(reference))
        self.assertEqual(example_display(raw)["arms"], raw["arms"])
        self.assertEqual(raw["effects"]["gap"]["direction"], "unresolved")
        self.assertEqual(raw["naive"]["direction"], "positive")

    def test_missing_denominators(self):
        out = example()["result"]
        self.assertEqual(tuple(out["arms"]), ARMS)
        for arm in out["arms"].values():
            self.assertEqual(sum(arm["counts"].values()), 200)
            self.assertAlmostEqual(sum(arm["shares"].values()), 1.)
        gap = out["effects"]["gap"]
        self.assertAlmostEqual(gap["maximum"]-gap["minimum"],
                               sum(a["missing"] for a in out["arms"].values())/200)


class Planning(unittest.TestCase):
    def test_reference_grid(self):
        self.assertEqual(len(set(GRID)), 31)
        self.assertEqual(GRID[14], ("audience", 800, 16))
        self.assertEqual(GRID[20], ("block_gap", 800, 16))
        self.assertEqual(GRID[-1], ("block_gap", 3200, 32))
        self.assertEqual(TRIALS % BATCH, 0)
        self.assertEqual(truth("outage"), .08)
        for n, delta in [(1396, .15), (3140, .1), (12560, .05)]:
            self.assertLessEqual(planning(n, delta)["detectable"], delta)
            self.assertGreater(planning(n-4, delta)["detectable"], delta)
        self.assertLess(planning(6848, .1)["private_equivalence"], .8)
        self.assertGreaterEqual(planning(6852, .1)["private_equivalence"], .8)

    def test_outage_and_selective_loss(self):
        rng = np.random.default_rng(902)
        _, failed = ballots(rng, "outage", 3200, 16, 2)
        self.assertFalse(failed[..., ::2, :].any())
        self.assertTrue(failed[..., 1::2, :].any())
        code, _ = ballots(rng, "selective", 3200, 16, 2)
        original, _ = ballots(np.random.default_rng(903), "flat", 3200, 16, 2)
        selected, _ = ballots(np.random.default_rng(903), "selective", 3200, 16, 2)
        self.assertTrue((code == 3).any())
        for j in range(4):
            base, after = original[..., j, :], selected[..., j, :]
            self.assertTrue((after == 3).any())
            self.assertTrue(((base[after == 3] == 0) == (j in (1, 2))).all())
            self.assertTrue((after[after != 3] == base[after != 3]).all())

    def test_decisions_on_boundary(self):
        tol = Fraction(2, 100)
        self.assertEqual(decision(1+tol, ">=", 1, tol), "reproduced")
        self.assertEqual(decision(1-tol, ">=", 1, tol), "stated")
        self.assertEqual(decision(1+tol, "<=", 1, tol), "stated")
        self.assertEqual(decision(1+2*tol, "<=", 1, tol), "refuted")

    def test_joint_gate_keeps_failure(self):
        rows = [dict(case=c, n=n, k=k, events=dict.fromkeys(EVENTS, 0)) for c, n, k in GRID]
        result = verdicts(rows, dict.fromkeys(["L775", "L776", "L777", "L778"]))
        self.assertNotIn("L774", {r["claim"] for r in result})
        self.assertEqual([r["verdict"] for r in result if r["claim"] == "L787"], ["refuted"]*2)

    def test_pooled_bounds_and_bias(self):
        row = dict(case="fixture", n=32, k=8, blocks=2, truth=.125, trials=1, failures=[0]*4,
                   outcomes=[[1, 5, 2, 0, 0] for _ in ARMS], events=dict.fromkeys(EVENTS, 0))
        self.assertEqual(summary(row)["bias"], -.125)
        row["outcomes"][1] = [1, 4, 2, 1, 0]
        self.assertEqual(summary(row)["bias"], "")
        self.assertEqual(summary(row)["minimum"], -.125)
        self.assertEqual(summary(row)["maximum"], 0.)

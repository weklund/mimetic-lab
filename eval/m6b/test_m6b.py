"""Deterministic examples and small fixtures outside the registered streams."""

from fractions import Fraction as F
from math import sqrt
import unittest

import numpy as np

from eval.m6a.analysis import contrast, critical
from . import choice, exact, loss, motives, study
from .common import TRIALS


class Loss(unittest.TestCase):
    def test_equal_rates_at_extremes(self):
        u = np.arange(80000, dtype=np.uint32)
        for p in (23, 35, 45, 67):
            for b in (None, 0, 1):
                old = np.zeros(len(u), dtype=bool)
                for step in loss.STEPS:
                    skip = loss.mask(u, p, step, b)
                    self.assertTrue((~old | skip).all())
                    self.assertEqual(int(skip.sum()), step*400)
                    expected = step*(4*p if b is None else p+300*b)
                    self.assertEqual(int(skip[:800*p].sum()), expected)
                    old = skip

    def test_reference_matches_m6a(self):
        law = loss.law("independent", 10, "random")
        self.assertEqual((law["minimum"], law["maximum"], law["crossing"]),
                         (F(-1, 200), F(39, 200), F(1, 21)))
        self.assertEqual(law["available"], F(1, 10))

    def test_optimized_counts_match_raw_slots(self):
        rng = np.random.default_rng(402)
        for case in ("varying", "independent", "null"):
            p, u = loss.seats(rng, case, 96, 3)
            for (step, name), (t, m) in zip(loss.GRID, loss.series(p, u), strict=True):
                ps, vs = loss.TILTS.get(name, (None, None))
                for arm, b in enumerate((None, ps, None, vs)):
                    prob = p[..., arm, :]
                    vote = u[..., arm, :] < 800*prob
                    skip = loss.mask(u[..., arm, :], prob, step, b)
                    np.testing.assert_array_equal(m[..., arm], skip.sum(axis=(2, 3)))
                    np.testing.assert_array_equal(t[..., arm], (vote & ~skip).sum(axis=(2, 3)))
                    self.assertTrue(((m+t) <= 8).all())

    def test_hidden_invariance_and_adverse_limits(self):
        low = loss.law("independent", 4, "attenuate")
        high = loss.law("independent", 4, "inflate")
        self.assertEqual(low["lost"][::2], high["lost"][::2])
        self.assertEqual(high["minimum"]-low["minimum"], F(3, 100))
        self.assertEqual(high["maximum"]-high["minimum"], F(8, 100))

    def test_allocation_witness(self):
        audit = exact.loss_checks()
        self.assertEqual(len(audit["laws"]), 155)
        self.assertEqual([r["gap"] for r in audit["completions"]], ["1/20", "-1/20"])


class Naming(unittest.TestCase):
    def test_exact_shares(self):
        self.assertEqual(choice.truth("identity")["q"], F(1, 7))
        self.assertEqual(choice.truth("willingness")["A"], F(1, 5))
        self.assertEqual(choice.truth("mixed")["q"], F(1, 16))
        salience = choice.truth("salience")
        self.assertEqual((salience["S"], salience["q"]), (F(3, 50), 0))

    def test_couplings(self):
        tables = exact.transport()
        self.assertEqual(list(tables), list(range(36)))
        for k, table in tables.items():
            self.assertEqual(table[1][0], k)
            self.assertEqual([sum(r) for r in table], [35, 35, 30])
            self.assertEqual([sum(r) for r in zip(*table)], [45, 25, 30])

    def test_ratios_use_pooled_counts(self):
        t = np.array([[[2, 2, 2, 2], [2, 2, 2, 6], [2, 2, 2, 3]]])
        a = np.array([[[4, 4, 4, 2], [4, 4, 4, 8], [4, 4, 4, 6]]])
        lo, hi = choice.analyze(t, a)["q"]
        residual = [3*(x-y*11/16)/16 for x, y in ((2, 2), (6, 8), (3, 6))]
        width = critical(2, .975)*sqrt(sum(v*v for v in residual)/6)
        self.assertAlmostEqual(float(lo[0]), 11/16-.5-width)
        self.assertAlmostEqual(float(hi[0]), 11/16-.5+width)

    def test_common_estimator(self):
        t, a = choice.ballots(np.random.default_rng(604), "mixed", 320, 4)
        result = choice.analyze(t, a)
        for key, contrast_name in (("T", "gap"), ("private", "private"), ("visible", "visible")):
            _, _, lo, hi = contrast(t, 0*t, 8, contrast_name)
            np.testing.assert_allclose(result[key], [lo, hi], atol=1e-14)

    def test_no_namers_and_zero_variance(self):
        zero = np.zeros((1, 4, 4), dtype=int)
        a = zero.copy()
        a[:, :, :3] = 8
        results = choice.analyze(zero, a)
        self.assertEqual(tuple(float(v[0]) for v in results["q"]), (-2, 2))
        self.assertEqual(tuple(float(v[0]) for v in results["S"]), (-4, 4))
        self.assertFalse(choice.events(results, choice.truth("flat"))["q_equivalent"][0])
        with self.assertRaises(ValueError):
            choice.analyze(a, zero)

    def test_strict_sign_and_equivalence(self):
        intervals = {k: (np.array([0.]), np.array([.05])) for k in
                     (*choice.truth("flat"), "A_90", "q_90")}
        flags = choice.events(intervals, choice.truth("flat"))
        for k in ("q_positive", "q_equivalent", "A_equivalent", "either"):
            self.assertFalse(flags[k][0])


class Motives(unittest.TestCase):
    def test_substitution_in_combination(self):
        for probe in motives.PROBES:
            r = motives.probabilities("R", probe)
            m = motives.probabilities("M", probe)
            self.assertEqual(r == m, probe != "joint")
            self.assertEqual(m, motives.probabilities("F", probe))

    def test_minimal_sets(self):
        _, checks = exact.motive_checks()
        self.assertEqual(len(checks["subsets"]), 32)
        self.assertEqual(len(checks["minimum"]["5"][0]), 4)
        self.assertEqual(len(checks["minimum"]["6"][0]), 5)

    def test_likelihood_vs_integer_weights(self):
        rng = np.random.default_rng(5123)
        for panel in motives.PANELS:
            for rule in motives.RULES:
                x = motives.generate(rng, panel, 400, 5, rule, 8)
                for size in motives.LISTS[panel]:
                    patterns = np.array(list(motives.TEMPLATES.values())[:size])[:, motives.PANELS[panel]]
                    exact_calls = [motives.exact_call(counts, patterns) for counts in x]
                    np.testing.assert_array_equal(motives.classify(x, panel, size), exact_calls)

    def test_blind_assignment_and_tie(self):
        single = np.array([[[450, 250, 300]]*4])
        self.assertEqual(motives.classify(single, "Singles", 5).item(), 0)
        self.assertEqual(motives.classify(single, "Singles", 6).item(), 6)
        combo = np.array([[[450, 250, 300]]*4 + [[350, 350, 300]]])
        self.assertEqual(motives.classify(combo, "Joint", 6).item(), 5)
        self.assertEqual(motives.classify(single[:, :1], "Original", 5).item(), 5)

    def test_invalid_panel_inputs(self):
        with self.assertRaises(ValueError):
            motives.classify(np.zeros((1, 5, 3), dtype=int), "Original", 5)
        with self.assertRaises(ValueError):
            motives.generate(np.random.default_rng(44), "Joint", 31, 5, "M", 3)


class Decisions(unittest.TestCase):
    def test_boundaries(self):
        a = study.ALLOWANCE
        x = F(4, 5)
        self.assertEqual(study.decision(x+a, ">=", x), "reproduced")
        self.assertEqual(study.decision(x-a, ">=", x), "stated")
        self.assertEqual(study.decision(x+a, "<=", x), "stated")
        self.assertEqual(study.decision(x+2*a, "<=", x), "refuted")
        self.assertEqual(study.decision(x+a, ">=", x, 2*a), "stated")

    def test_verdict_ledger_on_artificial_extremes(self):
        # Construct only counters. Never call the registered simulation here.
        q1 = [dict(profile=c, n=n, half_points=s, pattern=p,
                   events=dict(coverage=TRIALS, positive=0, naive_positive=0))
              for c, n in loss.PROFILES for s, p in loss.GRID]
        zeros = dict.fromkeys(("either", "q_positive", "A_positive", "identity_only",
                               "naming_only", "both_positive", "S_positive", "gap_without_visible"), 0)
        q2 = [dict(case=c, n=n, events=zeros) for c, n in choice.GRID]
        q3 = [dict(panel=p, n=n, strength=h, rule=r, size=k,
                   events=dict(correct=0, wrong=0, M=0, abstain=TRIALS))
              for p, (n, h), r in motives.GRID for k in motives.LISTS[p]]
        verdicts = study.verdicts(dict.fromkeys(("L789", "L790", "L791", "L792")), (q1, q2, q3))
        self.assertEqual(len({x["claim"] for x in verdicts}), 25)
        for x in verdicts:
            if x["claim"] == "L793":
                self.assertEqual(x["verdict"], "reproduced")
            if x["claim"] in ("L805", "L811"):
                self.assertEqual(x["verdict"], "refuted")

    def test_counts_and_denominators(self):
        self.assertEqual((len(loss.PROFILES), len(choice.GRID), len(motives.GRID)), (5, 24, 84))
        self.assertEqual(113*TRIALS, 1851392)
        row = dict(events=dict(M=TRIALS//2, abstain=TRIALS//2))
        result = study.summary(3, row)
        self.assertEqual(result["M"], .5)
        self.assertEqual(result["R"], "")
        self.assertEqual(result["M_mcse"], .5/sqrt(TRIALS))

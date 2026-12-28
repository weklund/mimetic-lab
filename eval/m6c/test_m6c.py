"""Fixtures exercise the history law and inference without registered random streams."""

from fractions import Fraction as Q
from itertools import product
import unittest

import numpy as np

from . import laws, sample, study


class Histories(unittest.TestCase):
    def test_all_cells_and_causal_order(self):
        for rule, u, audience, time, record in product(*laws.FACTORS[:-1]):
            for arm in laws.CELLS:
                ballot = []
                for price in ("free", "paid"):
                    p = laws.law(rule, u, audience, time, record, price, arm)
                    self.assertEqual(sum(p), 1)
                    self.assertGreaterEqual(min(p), 0)
                    self.assertFalse(any(prob for h, prob in zip(laws.HISTORIES, p)
                                         if h[2] not in ("B", h[1])))
                    xy = [sum(p[i:i+3]) for i in range(0, 27, 3)]
                    ballot.append(xy)
                    shift = Q(u, 100) if arm == "VS" and rule != "N" else Q()
                    x = [sum(xy[i:i+3]) for i in range(0, 9, 3)]
                    self.assertEqual(x, [Q(35, 100)+shift, Q(35, 100)-shift, Q(3, 10)])
                self.assertEqual(*ballot)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            laws.law("X", 10, "gone", "delay", "strong", "paid", "VH")

    def test_withdrawal_erases_marginal_effect_but_not_linked_effect(self):
        def arm(name):
            return laws.margins(laws.law("E", 10, "gone", "delay", "neutral", "paid", name))
        a, b = arm("VH"), arm("VS")
        self.assertEqual(a["y"], b["y"])
        self.assertEqual(b["tt"]-a["tt"], Q(1, 10)*Q(2, 5)*Q(7, 20))
        self.assertLess(b["retain_given_x"], a["retain_given_x"])

    def test_retraction_redirects_and_resets_policy(self):
        p = laws.law("M", 10, "gone", "delay", "strong", "paid", "VS")
        m = laws.margins(p)
        ordinary = Q(35, 100)
        induced = Q(6, 100)
        self.assertEqual(m["y"], ordinary/5 + induced*4/5)
        self.assertEqual(m["z"], ordinary/5*Q(3, 20) + induced*Q(2, 5))
        self.assertEqual(m["other"], (ordinary-induced + ordinary/5 + induced/20)*Q(3, 20))
        self.assertEqual(m["tt"]+m["to"]+m["tb"], m["x"])

    def test_exact_fixture(self):
        histories, contrasts, loss = laws.tables()
        self.assertEqual([len(x) for x in (histories, contrasts, loss)], [384, 576, 1152])
        checks = laws.exact_checks(contrasts)
        self.assertEqual(checks, dict.fromkeys(("L814", "L820", "L826", "L827"), True))
        d = Q(3, 100)
        self.assertEqual(laws.bounds(d, d/(1+d))[0], 0)
        self.assertEqual(laws.bounds(-d, d/(1+d))[1], 0)


class Sampling(unittest.TestCase):
    def test_inverse_endpoints_and_order(self):
        scale, indexes = sample.lookup("D", 5)
        n = 11
        actual = sample.draw(np.random.default_rng(61), indexes, n, 7)
        u = np.random.default_rng(61).integers(0, scale, (7, 4, n), dtype=np.uint32)
        for k, (record, arm) in enumerate(sample.PANELS):
            p = laws.law("D", 5, "gone", "delay", record, "paid", arm)
            endpoints = np.cumsum([int(x*scale) for x in p])
            np.testing.assert_array_equal(indexes[k],
                                          np.searchsorted(endpoints, np.arange(scale), side="right"))
            for i in range(7):
                h = np.searchsorted(endpoints, u[i, k], side="right")
                np.testing.assert_array_equal(actual[i, k], np.bincount(h, minlength=27))

    def test_threshold_against_direct_arithmetic(self):
        rng = np.random.default_rng(37)
        for n in (100, 400, 1200, 3200):
            for w in ((-1, 1), (1, -1, -2, 2)):
                counts = rng.integers(0, n+1, size=(1000, len(w)))
                p = counts/n
                var = ((p*(1-p)) @ np.square(w))/n
                np.testing.assert_array_equal(sample.positive(counts, w, n),
                                              (var > 0) & (p @ w > 1.96*np.sqrt(var)))
        self.assertFalse(sample.positive([[0, 100]], (-1, 1), 100)[0])
        with self.assertRaises(ValueError):
            sample.positive([[1, 2]], (-1, 1), 3201)

    def test_same_trial_screen(self):
        a = np.zeros((3, 4, 27), dtype=np.int64)
        t = np.array([[5, 55, 5, 55], [5, 65, 5, 25], [5, 5, 5, 55]])
        a[:, :, 0], a[:, :, -1] = t, 100-t
        calls = sample.score(a, 100)
        self.assertEqual(tuple(calls), sample.EVENTS)
        self.assertEqual(calls["simple"].tolist(), [True, True, False])
        self.assertEqual(calls["strict"].tolist(), [True, False, False])
        self.assertEqual(calls["resistance"].tolist(), [True, False, True])

    def test_decisions_and_all_components(self):
        for op, sign in ((">=", 1), ("<=", -1)):
            for k, expected in ((22, "reproduced"), (-22, "stated"), (-23, "refuted")):
                self.assertEqual(study.decision(Q(500+sign*k, 1000), op, Q(1, 2), study.PAD),
                                 expected)
        rows = [dict(rule=r, n=n, uptake_pct=u, events=dict.fromkeys(sample.EVENTS, 0))
                for r in laws.RULES for n, u in sample.BUDGETS]
        gates = {"L814": True, "L820": True, "L826": True, "L827": False}
        results = study.verdicts(gates, rows)
        self.assertEqual(len(results), 30)
        self.assertEqual({r["claim"] for r in results}, {f"L{i}" for i in range(814, 834)})
        self.assertTrue(all(r["verdict"] == "refuted" for r in results
                            if r["claim"] in ("L824", "L827")))
        self.assertEqual(sum(r["allowance"] == .044 for r in results), 4)


if __name__ == "__main__":
    unittest.main()

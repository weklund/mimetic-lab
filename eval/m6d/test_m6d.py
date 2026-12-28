"""Exact and separate-seed fixtures. No registered series are drawn here."""

from fractions import Fraction as Q
from itertools import product
import unittest

import numpy as np

from . import exact, laws, sample, study


class Histories(unittest.TestCase):
    def test_mass_and_time_order(self):
        for cell in product(*laws.FACTORS, laws.ARMS):
            r, u, v, _, _, menu, arm = cell
            p = laws.law(*cell)
            shift = Q(10 if v == "public" else u, 100) if arm == "shown" and r != "N" else 0
            self.assertEqual(sum(p), 1)
            self.assertGreaterEqual(min(p), 0)
            self.assertEqual(sum(p[:9]), Q(7, 20)+shift)
            for h, prob in zip(laws.HISTORIES, p, strict=True):
                if menu == "limited" and h[2] not in ("B", h[1]):
                    self.assertEqual(prob, 0)
                if menu == "open":
                    self.assertGreater(prob, 0)

    def test_open_does_not_displace_eligible_sanction(self):
        for r, u, v, reminder, record in product(*laws.FACTORS[:-1]):
            limited = laws.law(r, u, v, reminder, record, "limited", "shown")
            opened = laws.law(r, u, v, reminder, record, "open", "shown")
            for i, h in enumerate(laws.HISTORIES):
                if h[1] == h[2] != "B":
                    self.assertEqual(limited[i], opened[i])

    def test_mixture_keeps_the_same_state(self):
        # An equal mixture at release. Multiplying separate average rates is wrong.
        def cell(rule):
            return laws.law(rule, 10, "public", "release", "strong", "limited", "shown")
        middle = [(x+y)/2 for x, y in zip(cell("M"), cell("D"), strict=True)]
        self.assertEqual(tuple(middle), cell("P"))
        self.assertNotEqual(Q(1, 2)*Q(13, 40), (Q(4, 5)*Q(1, 2)+Q(1, 5)*Q(3, 20))/2)

    def test_check_earlier_data_and_sensitivity(self):
        hist, effects, rows = exact.tables()
        self.assertEqual([len(x) for x in (hist, effects, rows)], [768, 1152, 48])
        swaps = exact.swaps()
        self.assertEqual(len(swaps), 9)
        self.assertEqual(exact.checks(effects, rows, swaps),
                         {f"L{i}": True for i in (834, 835, 836, 841, 847, 848, 849)})
        for row in swaps:
            self.assertEqual(row["gap"], Q(6, 100)*Q(1, 5)*Q(row["m_pct"]-row["d_pct"], 100))

    def test_private_shifts_and_signed_action(self):
        _, _, rows = exact.tables()
        d = {r["rule"]: r for r in rows if r["record"] == "strong" and r["private_pct"] == 5}
        self.assertEqual(d["M"]["raw_y"], Q(24, 1000))
        self.assertEqual(d["M"]["adjusted"], 0)
        self.assertEqual(d["D"]["adjusted"], Q(36, 1000)*Q(1, 20))
        self.assertEqual(d["F"]["open_w"], Q(6, 100)*Q(4, 5)*Q(3, 4)*Q(2, 5))
        self.assertEqual(d["D"]["open_w"], 0)

    def test_input_guards(self):
        with self.assertRaises(ValueError):
            laws.law("N", 5, "public", "release", "strong", "open", "unknown")
        with self.assertRaises(ValueError):
            laws.action("O", Q(3, 20), "open", Q(9, 10))


class Inference(unittest.TestCase):
    def test_cdf_and_histories(self):
        table = sample.lookup("P", 5)
        scale = table.shape[1]
        n = 17
        observed = sample.draw(np.random.default_rng(901), table, n, 3)
        u = np.random.default_rng(901).integers(scale, size=(3, 8, n), dtype=np.uint32)
        for i, ((v, r, m), a) in enumerate(product(sample.PANELS, laws.ARMS)):
            probs = laws.law("P", 5, v, r, "strong", m, a)
            cuts = np.cumsum([int(p*scale) for p in probs])
            np.testing.assert_array_equal(table[i], np.searchsorted(cuts, np.arange(scale), side="right"))
            for j in range(3):
                actual = np.searchsorted(cuts, u[j, i], side="right")
                np.testing.assert_array_equal(observed[j, i], np.bincount(actual, minlength=27))

    def test_count_threshold_and_overflow(self):
        # At n=1 and variance numerator 625, signal 49 meets the threshold exactly.
        for n, signal, variance, yes in ((1, 49, 625, False), (1, 50, 625, True),
                                         (6400, 6400**2, 8*6400**4, True),
                                         (400, 8, 0, False), (400, -9, 1, False)):
            result = sample.positive(np.array([signal]), np.array([variance]), n)
            self.assertEqual(bool(result[0]), yes)

    def test_covariance_against_observer_influence_scores(self):
        rng = np.random.default_rng(43)
        for n in (400, 1600, 6400):
            x = rng.random((32, 8, n)) < np.linspace(.32, .6, 8)[None, :, None]
            y = x & (rng.random(x.shape) < np.linspace(.7, .3, 8)[None, :, None])
            observed = sample.adjusted(x.sum(2), y.sum(2), (x & y).sum(2), n)
            a, b = x.mean(2), y.mean(2)
            ax, ay, bx, by = a[:, 1]-a[:, 0], b[:, 1]-b[:, 0], a[:, 5]-a[:, 4], b[:, 5]-b[:, 4]
            variance = np.zeros(len(x))
            for i in (0, 1, 4, 5):
                gx, gy = (-by, bx) if i < 2 else (ay, -ax)
                variance += (gx[:, None]*x[:, i]+gy[:, None]*y[:, i]).var(axis=1)/n
            np.testing.assert_array_equal(observed, ay*bx-by*ax > 1.96*np.sqrt(variance))

    def test_signed_denominator_and_nesting(self):
        h = np.zeros((2, 8, 27), dtype=np.int64)
        h[:, :, -1] = 100
        h[:, 7, -1] = 70
        h[:, 7, laws.HISTORIES.index("TBT")] = [25, 5]
        h[:, 7, laws.HISTORIES.index("TBO")] = [5, 25]
        calls = sample.score(h, 10, 100)
        self.assertEqual(tuple(calls), sample.EVENTS)
        self.assertEqual(calls["open_w"].tolist(), [True, False])
        self.assertTrue(calls["weak"].all())
        self.assertFalse(calls["adjusted"].any())
        self.assertFalse(calls["both_z"].any())

    def test_allowance_and_ledger(self):
        for op, sign in ((">=", 1), ("<=", -1)):
            for k, label in ((28, "reproduced"), (-28, "stated"), (-29, "refuted")):
                self.assertEqual(study.decision(Q(500+sign*k, 1000), op, Q(1, 2), study.PAD), label)
        raw = [dict(rule=r, n=n, private_pct=u, events=dict.fromkeys(sample.EVENTS, 0))
               for r in laws.RULES for n, u in sample.BUDGETS]
        checks = {f"L{i}": True for i in (834, 835, 836, 841, 847, 848, 849)}
        rows = study.verdicts(checks, raw)
        self.assertEqual(len(rows), 24)
        self.assertEqual(sum(r["allowance"] == .056 for r in rows), 2)
        self.assertEqual({r["verdict"] for r in rows if r["claim"] == "L844"}, {"refuted"})


if __name__ == "__main__":
    unittest.main()

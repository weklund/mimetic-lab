"""Fixtures use hand-built counts and separate seeds. No registered draws."""

from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import unittest

import numpy as np

from . import exact, forecast, holdout, observed, study, tasks
from .common import HOLDOUT, TRIALS


class Laws(unittest.TestCase):
    def test_final_responses(self):
        rows, recording, losses, audience = exact.task_tables()
        self.assertEqual((len(rows), len(recording), len(losses), len(audience)), (252, 7, 21, 7))
        for row in rows:
            probs = [row[k] for k in ("target", "other", "remaining")]
            self.assertGreaterEqual(min(probs), 0)
            self.assertEqual(sum(probs), 1)
        self.assertEqual(tasks.first_law("I")[11], (1500, 3250, 5250))
        self.assertEqual(tasks.first_law("W")[7], (720, 4120, 5160))
        self.assertEqual(tasks.first_law("I")[:8], tasks.first_law("A")[:8])

    def test_cross_product_and_bounds(self):
        d = exact.delta(tasks.first_law("I"))
        self.assertEqual(exact.cross(d), Q(48, 10000))
        self.assertEqual(exact.loss_bounds(d, Q()), (exact.cross(d),)*2)
        r = Q(1, 100)
        low, high = exact.loss_bounds(d, r)
        neutral = Q(8, 100)*(1-r)
        self.assertEqual(low, (neutral-r)**2-(Q(16, 1000)*(1-r)+r)*(Q(1, 10)*(1-r)+r))
        self.assertGreater(high, exact.cross(d))

    def test_separate_evaluators(self):
        _, _, _, rows = exact.task_tables()
        by = {r["rule"]: r for r in rows}
        self.assertEqual(by["B"]["booking_joint"], Q(1, 25))
        self.assertEqual(by["B"]["booking_link"], 0)
        self.assertEqual(by["B"]["booking_past"], Q(1, 50))
        self.assertEqual(by["H"]["link_gap"], Q(1, 25))
        self.assertEqual(by["K"]["link_gap"], 0)


class Estimation(unittest.TestCase):
    def test_gate_and_null(self):
        for n in (400, 1600, 6400):
            counts = np.array([[r[0]*n//10000 for r in tasks.first_law(rule)]
                               for rule in ("I", "M", "W")])
            e = tasks.first_events(counts, n)
            self.assertEqual(e["no_leverage"].tolist(), [n == 400, n == 400, True])
            self.assertFalse(e["gated"][1])
            self.assertFalse(e["gated"][2])
        self.assertTrue(e["gated"][0])
        self.assertTrue(np.all(tasks.first_events(np.zeros((4, 16), dtype=int), 1600)["no_leverage"]))

    def test_gradient_and_thresholds(self):
        rng = np.random.default_rng(732)
        for n in (400, 1600, 6400):
            counts = rng.integers(1, n, size=(1000, 16))
            p = counts/n
            d = p[:, 1::2]-p[:, ::2]
            v = (p*(1-p)/n).reshape(-1, 8, 2).sum(2)
            grad = np.stack([d[:, 2], d[:, 5], -d[:, 4], -d[:, 3]], axis=1)
            var = (grad**2*v[:, [5, 2, 3, 4]]).sum(1)
            expected = d[:, 5]*d[:, 2]-d[:, 4]*d[:, 3] > 1.96*np.sqrt(var)
            np.testing.assert_array_equal(tasks.first_events(counts, n)["ungated"], expected)
        call = tasks.positive(np.array([49, 50, 99]), np.array([625, 625, 0]), 1)
        self.assertEqual(call.tolist(), [False, True, False])

    def test_audience_specificity(self):
        n = 6400
        counts = np.array([[r[0]*n//10000 for r in tasks.audience_law(rule)]
                           for rule in ("K", "H", "B")])
        out = tasks.audience_events(counts, n)
        self.assertEqual(out["link_both"].tolist(), [False, True, False])
        self.assertTrue(out["endpoints"].all())
        self.assertEqual(out["booking_joint"].tolist(), [False, False, True])


class ObservedAccuracy(unittest.TestCase):
    def test_all_cells_including_inactive_and_signed_differences(self):
        # Cell 3 predicts 16 points. Other cells predict zero. The second
        # count channel is deliberately different from complete outcomes.
        counts = np.full((4, 14, 2), 400, dtype=np.uint16)
        counts[:, 5, 0] = [976, 848, 977, 912]
        counts[:, :, 1] = 0
        counts[3, 13, 0] -= 65
        paired = np.zeros((4, 7), dtype=int)
        paired[:, 2] = 512
        errors = observed.max_error(paired, counts)
        np.testing.assert_array_equal(errors, [64, 64, 65, 65])
        np.testing.assert_array_equal(observed.hits(errors, 3200), [True, True, False, False])

    def test_two_point_boundary_at_each_budget(self):
        for n in HOLDOUT:
            limit = n//50
            errors = np.array([0, limit-1, limit, limit+1])
            np.testing.assert_array_equal(observed.hits(errors, n), [True, True, True, False])


class Forecasts(unittest.TestCase):
    def setUp(self):
        self.n = 800
        self.control = np.array([[[240, 320, t*8] for t in (16, 12, 16, 6, 12, 16, 12, 16)]])

    def counts(self, effects):
        a = np.full((1, 14, 2), 64, dtype=np.int64)
        a[:, 1::2, :] += np.array(effects)[:, None]*8
        return a

    def test_every_forecast_matches_public_design(self):
        design = Path(__file__).parents[1] / "models/m6e-design.md"
        cells = [line.split("|") for line in design.read_text().splitlines()
                 if line.startswith("| ") and line.split("|")[1].strip().isdigit()]
        self.assertEqual([int(row[1]) for row in cells], list(range(1, 8)))
        self.assertEqual(tuple("".join(row[-2].split()) for row in cells), forecast.CELLS)
        # The repaired booking in cell 6 cannot activate the repair rule.
        self.assertEqual([int("R" in cell) for cell in forecast.CELLS], [0, 0, 1, 1, 0, 0, 1])
        for i, rule in enumerate(forecast.CANDIDATES):
            with self.subTest(rule=rule):
                np.testing.assert_array_equal(forecast.MASK[i], holdout.truth(rule) > 0)

    def test_control_only(self):
        paired, product_estimate = forecast.predict(self.control, self.n)
        self.assertEqual(percentage_points(paired[0, 2, 2], self.n), 16)
        self.assertEqual(percentage_points(paired[0, 3, 2], self.n), 6)
        np.testing.assert_array_equal(product_estimate[0, 2], product_estimate[0, 3])
        self.assertEqual(forecast.probe_thresholds(True)[3].tolist(), [1540, 3700, 6760])

    def test_feasibility_agrees_with_exact_sets(self):
        for row in exact.worlds():
            counts = self.counts(holdout.truth(row["rule"]))
            for mode in ("paired", "marginal"):
                support = holdout.feasible(self.control, counts, self.n, 0, mode)[0]
                self.assertEqual("".join(r for r, ok in zip(forecast.CANDIDATES, support) if ok), row[mode])
        self.assertEqual(holdout.truth("Z").tolist(), [0, 0, 8, 14, 6, 14, 6])

    def test_common_parameter_must_fit_all_cells(self):
        # Every active effect is marginally admissible by itself, but these
        # three cannot share one activation probability.
        obs = self.counts([0, 0, 6, 16, 0, 6, 0])
        self.assertFalse(holdout.feasible(self.control, obs, self.n, 0, "marginal").any())
        drift = self.counts([0, 0, 11, 11, 0, 11, 0])
        both = holdout.feasible(self.control, drift, self.n, 0, "drift5")
        self.assertEqual(holdout.classification(both, "I")["true_multiple"], 1)

    def test_missing_outcomes_contain_complete_set(self):
        rng = np.random.default_rng(873)
        controls = np.repeat(self.control, 200, axis=0)
        counts = rng.integers(40, 160, size=(200, 14, 2))
        counts[:, :, 1] = counts[:, :, 0]-rng.integers(0, 25, size=(200, 14))
        base = holdout.feasible(controls, counts, self.n, 56, "paired")
        for mode in ("loss3", "drift2", "drift5"):
            self.assertFalse(np.any(base & ~holdout.feasible(controls, counts, self.n, 56, mode)))

    def test_off_list_and_decisions(self):
        possible = np.eye(8, dtype=bool)
        self.assertEqual(holdout.classification(possible, "U")["wrong"], 8)
        self.assertEqual(holdout.classification(possible, "I")["correct"], 1)
        for op, sign in ((">=", 1), ("<=", -1)):
            for k, label in ((42, "reproduced"), (-42, "stated"), (-43, "refuted")):
                self.assertEqual(study.decision(Q(500+sign*k, 1000), op, Q(1, 2), study.PAD), label)

    def test_ledger_fixture(self):
        rows = []
        for stage, rules, sizes in ((1, tasks.INITIAL, tasks.BUDGETS), (2, tasks.AUDIENCE, tasks.BUDGETS)):
            fn = tasks.first_events if stage == 1 else tasks.audience_events
            events = fn(np.zeros((1, 16 if stage == 1 else 20), dtype=int), 400)
            for rule, n in product(rules, sizes):
                rows.append(dict(stage=stage, rule=rule, n=n, events=dict.fromkeys(events, 0)))
        for rule, n in product(holdout.WORLDS, HOLDOUT):
            analyses = [dict(regime=z, mode=m, events=dict(paired_accurate=0, product_accurate=0,
                        correct=0, wrong=0, empty=TRIALS)) for z, m in product(forecast.REGIMES, holdout.MODES)]
            rows.append(dict(stage=3, rule=rule, n=n, analyses=analyses))
        gates = {f"L{i}": True for i in (854, 855, 861, 862, 867, 868)}
        ledger = study.verdicts(gates, rows)
        self.assertEqual(len({x["claim"] for x in ledger}), 24)
        self.assertEqual(sum(x["allowance"] == .084 for x in ledger), 4)
        self.assertEqual({x["verdict"] for x in ledger if x["claim"] == "L872"}, {"refuted"})


def percentage_points(numerator, n):
    return Q(int(numerator)*100, n*n)


if __name__ == "__main__":
    unittest.main()

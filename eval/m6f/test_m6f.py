"""Fixtures and regression checks. No registered M6f draws are generated here."""

from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as Q
from io import StringIO
from itertools import product
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

from . import __main__ as cli
from . import exact, inference, laws, portability, sample, study


class Populations(unittest.TestCase):
    def test_m6e_anchor(self):
        from eval.m6e.tasks import first_law
        for rule in "IPW":
            np.testing.assert_array_equal(laws.timing(rule)[:12], np.array(first_law(rule)[:12])*100)
        self.assertEqual(laws.arm("L", "J", 1, 1, "A"), (90000, 340000, 570000))
        self.assertEqual(laws.arm("F", "J", 1, 1, "G")[0], 98000)

    def test_hidden_and_complete(self):
        bank = [laws.timing(rule) for rule in laws.WORLDS]
        for cells in bank:
            self.assertTrue(np.all(cells.sum(1) == laws.UNIT))
            self.assertTrue(np.all(cells >= 0))
            np.testing.assert_array_equal(cells[::2], bank[0][::2])
        for stage, label in product((2, 3), laws.ROWS):
            cells, missing, shared = laws.law(stage, label)
            self.assertEqual(len(cells), 16 if stage == 2 else 4)
            self.assertEqual(shared, label in ("source", "joint"))
            self.assertLessEqual(max(missing), 30000)
        self.assertEqual(laws.law(3, "joint")[0][3, 0], 425000)

    def test_alias_and_probes(self):
        np.testing.assert_array_equal(laws.profile("I"), laws.profile("H"))
        np.testing.assert_array_equal(laws.timing("I")[:24], laws.timing("D")[:24])
        self.assertFalse(np.array_equal(laws.timing("I")[24:], laws.timing("D")[24:]))
        np.testing.assert_array_equal(laws.probes("G"), [625000, 900000, 750000])

    def test_corner_change(self):
        effects = (Q(8,100), Q(8,100), Q(16,1000), Q(1,10))
        t = exact.threshold(effects)
        self.assertEqual(t, Q(2,117))
        self.assertEqual(exact.corners(exact.minimum_box(effects,t))[0], 0)
        self.assertEqual(exact.corners(exact.minimum_box(effects,Q(1))), (-2,2))
        self.assertIsNone(exact.threshold((1, 1, 1, 1)))
        self.assertTrue(exact.prior()[1])

    def test_rational_grid(self):
        for e in product([Q(k, 4) for k in range(5)], repeat=4):
            t = exact.threshold(e)
            if t:
                for m in (t/2, t):
                    lo, _ = exact.corners(exact.minimum_box(e, m))
                    self.assertEqual(lo, (1-m)*((1-m)*exact.cross(*e)-m*sum(e)))
                low, high = exact.corners(exact.minimum_box(e, (1+t)/2))
                self.assertLessEqual(low, 0)
                self.assertGreaterEqual(high, 0)


class Estimation(unittest.TestCase):
    def test_gate_and_exact_ties(self):
        b = inference.Band(np.array([49, 50, 90]), np.array([49, 50, 90]), np.array([625,625,0]))
        np.testing.assert_array_equal(b.positive(1), [False,True,False])
        x = np.array([32, 33, 34])
        v = 1600**3//2401
        np.testing.assert_array_equal(inference.Band(x,x,np.array([v,v,v+1])).precise(1600),
                                      [False,True,False])

    def test_variances(self):
        x = np.array([20,55,45])
        p = inference.proportion(x, 10, 100)
        np.testing.assert_array_equal(p.variance, [2100,2475,2500])
        np.testing.assert_array_equal(inference.proportion(x,10,100,True).variance-p.variance,
                                      [135,135,135])

    def test_propagation(self):
        h = 6400
        counts = np.random.default_rng(215).integers(250, 2800, (800, 8))
        arms = [inference.proportion(x, 0, h) for x in counts.T]
        b, c, d, a = [arms[k+1]-arms[k] for k in range(0, 8, 2)]
        out = a*b-c*d
        p = counts/h
        nt, st, nj, sj = (p[:, 1::2]-p[:, ::2]).T
        v = (p*(1-p)/h).reshape(-1,4,2).sum(2)
        se = np.sqrt((np.stack([sj, nj, st, nt], axis=1)**2*v).sum(1))
        np.testing.assert_array_equal(out.positive(h), sj*nt-st*nj > 1.96*se)

    def test_arbitrary_completions(self):
        x = np.array([320, 330, 220, 240, 290, 400, 255, 307])
        missing = np.array([1,3,0,2,2,1,3,0])
        arms = [inference.proportion(np.array([v]), m, 1600) for v,m in zip(x,missing,strict=True)]
        b,c,d,a = [arms[i+1]-arms[i] for i in range(0, 8, 2)]
        results = []
        for corners in product([0,1], repeat=8):
            value = x+missing*corners
            nt,st,nj,sj = value[1::2]-value[::2]
            results.append(sj*nt-st*nj)
        self.assertEqual(((a*b-c*d).low[0],(a*b-c*d).high[0]),(min(results),max(results)))

    def test_paired_direction_and_ambiguity(self):
        for rule in "AIH":
            chosen = laws.timing(rule)[None,:,:]//100
            counts = np.pad(chosen, ((0,0),(0,0),(0,1)))
            guesses = laws.probes(rule)[None,:]//100
            events, stats = inference.evaluate(counts, guesses, 1, rule, 10000, 2, False)
            self.assertEqual(events["EL"][0], rule == "A")
            self.assertEqual(events["pair"][0], rule in "IH")
            self.assertEqual(events["L_positive"][0], rule != "A")
            self.assertEqual(stats["EL"]["lower"], .0048 if rule == "A" else 0)
            self.assertAlmostEqual(stats["JR"]["lower"], .008 if rule == "A" else .068)

    def test_screen_inclusive(self):
        obs = laws.profile("I")[None,:]//100
        obs[0,0] += 100
        self.assertTrue(inference.possible(obs, 10000, 100)[0,0])
        self.assertFalse(inference.possible(obs, 10000, 99)[0,0])

    def test_randomized_fixtures(self):
        for stage, label in ((1,"D"), (2,"joint"), (3,"outage"), (3,"source")):
            cells, loss, shared = laws.law(stage,label)
            counts = sample.observations(np.random.default_rng(903), cells, loss, 400, shared, 53)
            self.assertTrue((counts.sum(2) == 400).all())
            self.assertEqual(bool(counts[:,:,3].sum()), label == "joint")

    def test_audience_joint_stress_boundaries(self):
        for count, status in ((3083, "refuted"), (3112, "refuted"), (3113, "stated"),
                              (3440, "stated"), (3441, "reproduced")):
            with self.subTest(count=count):
                self.assertEqual(study.decision(count, ">=", 80), status)

    def test_decisions(self):
        self.assertEqual(study.decision(2048, ">=", 46), "reproduced")
        self.assertEqual(study.decision(2048, "<=", 46), "stated")
        self.assertEqual(study.decision(2048, "<=", 45), "refuted")
        self.assertEqual(study.decision(2048, "<=", 45, True), "stated")
        self.assertEqual(study.decision(2048, ">=", 42, True), "reproduced")

    def test_full_ledger_on_null_fixtures(self):
        records = []
        for stage, i, j in laws.JOBS:
            label = (laws.WORLDS if stage == 1 else laws.ROWS)[i]
            h = laws.SIZES[j]*(4 if stage == 3 else 1)
            cells, loss, shared = laws.law(stage, label)
            outcomes = np.zeros((2, len(cells), 4), dtype=int)
            outcomes[:, :, 2] = h
            events, estimates = inference.evaluate(outcomes, np.zeros((2, 3), dtype=int),
                                                   stage, label, h, j, shared)
            records.append(dict(stage=stage, label=label, h=h, total=h*len(cells),
                                seed=[106660, stage, i, j], events=dict.fromkeys(events, 0),
                                totals=[[0, 0, h*laws.TRIALS, 0]]*len(cells), estimates=estimates))
        archive = study.archive(records)
        self.assertEqual(len(archive["rates.csv"].splitlines()), 817)
        self.assertEqual(len(archive["verdicts.csv"].splitlines()), 52)
        self.assertIn(b"L900,base L_positive", archive["verdicts.csv"])


class PlatformReplay(unittest.TestCase):
    def test_reference_split(self):
        for name in ("counts.jsonl", "estimates.csv", "rates.csv", "verdicts.csv"):
            self.assertEqual(portability.reference(name, False).parent, portability.ROOT)
            self.assertEqual(portability.reference(name, True).parent, portability.LINUX)
        for name in ("cells.csv", "budgets.csv", "thresholds.csv", "matches.csv", "contrasts.csv"):
            self.assertEqual(portability.reference(name, True), portability.reference(name, False))

    def test_changed_verdict_or_threshold_is_rejected(self):
        x = dict(claim="L898", test="fixture", count="1732", trials="4096", target=".7",
                 result="refuted", verdict="refuted")
        y = dict(x, count="1698")
        self.assertEqual(portability.changes([x], [y]), [("L898", "fixture", 1732, 1698)])
        for field in ("target", "result", "verdict", "test", "trials", "claim"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                portability.changes([x], [dict(y, **{field: "changed"})])
        with self.assertRaises(ValueError):
            portability.changes([x], [])


class ReplayCommand(unittest.TestCase):
    def setUp(self):
        self.files = dict.fromkeys(("cells.csv", "contrasts.csv", "matches.csv", "thresholds.csv",
                                   "budgets.csv", "counts.jsonl", "rates.csv", "estimates.csv",
                                   "verdicts.csv"), b"fixture")
        self.out = self.enterContext(redirect_stdout(StringIO()))
        self.err = self.enterContext(redirect_stderr(StringIO()))
        self.run_study = self.enterContext(patch.object(cli, "run", return_value=self.files))
        self.write = self.enterContext(patch.object(Path, "write_bytes", autospec=True))
        self.read = self.enterContext(patch.object(Path, "read_bytes", autospec=True,
                                                   return_value=b"fixture"))

    def command(self, system, machine, flag):
        with (patch("platform.system", return_value=system),
              patch("platform.machine", return_value=machine),
              patch("sys.argv", ["m6f", flag])):
            cli.main()

    def test_linux_actions_match_output(self):
        self.command("Linux", "x86_64", "--write")
        alternate = portability.SEPARATE
        shared = self.files.keys() - alternate
        self.assertCountEqual([c.args[0] for c in self.write.call_args_list],
                              [portability.LINUX/name for name in alternate])
        self.assertCountEqual([c.args[0] for c in self.read.call_args_list],
                              [portability.ROOT/name for name in shared])
        self.assertCountEqual(self.out.getvalue().splitlines(),
                              [name+" verified" for name in shared]+[name+" written" for name in alternate])

    def test_original_regeneration(self):
        self.command("Darwin", "arm64", "--write")
        self.read.assert_not_called()
        self.assertCountEqual([c.args[0] for c in self.write.call_args_list],
                              [portability.ROOT/name for name in self.files])

    def test_untested_write_stops_before_sampling(self):
        for system, arch in (("Linux", "aarch64"), ("Darwin", "x86_64"), ("Windows", "AMD64")):
            with self.subTest(system=system), self.assertRaises(SystemExit) as error:
                self.command(system, arch, "--write")
            self.assertEqual(error.exception.code, 2)
            self.assertIn(f"{system} {arch}", self.err.getvalue())
        self.run_study.assert_not_called()
        self.write.assert_not_called()

    def test_untested_check_is_read_only_and_names_fallback(self):
        self.command("Linux", "aarch64", "--check")
        self.assertIn("Linux aarch64", self.err.getvalue())
        self.assertIn("macOS ARM64", self.err.getvalue())
        self.assertCountEqual([c.args[0] for c in self.read.call_args_list],
                              [portability.ROOT/name for name in self.files])
        self.write.assert_not_called()

    def test_linux_shared_mismatch_identifies_host_and_file(self):
        self.read.return_value = b"stale"
        with self.assertRaisesRegex(ValueError, r"Linux x86_64.*cells\.csv"):
            self.command("Linux", "x86_64", "--write")
        self.write.assert_not_called()
        self.assertEqual(self.out.getvalue(), "")

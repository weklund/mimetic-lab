"""C3h preflight tests with deterministic schedules and artificial data."""

import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from .__main__ import compare as compare_files, events, outcomes, simulate, survival
from .model import N, OPENINGS, RULES, cells
from .schedule import ALL, GROUPS, PAIRS, USED, aligned, gap, signature, verify
from .score import COUNT, FOCUS, UNIT, combine, compare, decide, feasibility, score, summarize


class Schedules(TestCase):
    def test_census(self):
        verify()
        self.assertEqual(len(set(USED)), 117)
        self.assertEqual(sum(len(list(cells(r))) for r in RULES), 586)
        self.assertEqual(len({p.key for p in PAIRS}), 60)
        self.assertEqual(sum(p.keep for p in PAIRS), 50)
        for p in PAIRS:
            self.assertLess(gap(p.narrow), gap(p.wide))
            self.assertEqual(signature(ALL[p.wide]), signature(ALL[p.narrow]))

    def test_named_pair(self):
        self.assertIn(FOCUS, [p.key for p in PAIRS])
        self.assertEqual(FOCUS, "1569-1389")
        self.assertEqual(signature(ALL["1569"]), (1, 9, 21, 1))
        self.assertEqual((gap("1569"), gap("1389")), (1, 5))

    def test_triplet(self):
        names = GROUPS[1, 11, 24, 0]
        self.assertEqual(names, ["139B", "148B", "157B"])
        pairs = [p for p in PAIRS if p.wide in names]
        self.assertEqual(len(pairs), 3)
        self.assertEqual(sum(p.units for p in pairs), 3)
        self.assertFalse(any(p.keep for p in pairs))

    def test_residue(self):
        for name in ("248A", "1379", "147A"):
            self.assertTrue(aligned(ALL[name]))
        self.assertFalse(aligned(ALL["257A"]))
        self.assertFalse(aligned(ALL["1389"]))

    def test_opening_and_final_exposures(self):
        start = np.zeros((1, 12), dtype=np.int8)
        start[0, 11] = 1
        signals = np.ones((240, 1))
        u = np.full_like(signals, .99)
        u[[0, 239]] = .4
        u[228] = 0
        for name in ("1569", "248A", "357B"):
            periods = ALL[name]
            path = simulate("R", start, signals, u, periods)
            self.assertEqual(path[0, 12], 1 if 1 in periods else -1)
            self.assertEqual(path[0, -1], 1 if 11 in periods else -1)

    def test_encoding(self):
        path = np.zeros((4, 252), dtype=np.int8)
        path[0, 12:36] = 1
        path[1, 12:35] = -1
        path[2, -12:] = -1
        rows, _ = outcomes(path, np.ones(4))
        self.assertEqual(events(rows), bytes([12, 13, 12, 2, 240, 18, 241, 0]))
        self.assertEqual(len(survival("U")), 4)


class Inference(TestCase):
    def test_support(self):
        feasibility()
        self.assertEqual(COUNT, 1240)
        self.assertAlmostEqual(UNIT, .018164479256570627)

    def test_switches(self):
        a, b = (np.array(x, dtype=bool) for x in ([1,0,1,0], [0,1,1,0]))
        self.assertEqual(compare(a, b), (1, 1))
        self.assertEqual(compare(a, a), (0, 0))
        self.assertEqual(compare(~b, b), (2, 2))
        with self.assertRaises(ValueError):
            compare(a, b[:2])

    def test_one_triplet_member(self):
        hits = {p: np.zeros(N, dtype=bool) for p in USED}
        hits["139B"][:] = True
        out = summarize(hits)
        self.assertAlmostEqual(out["mean"]["D"]["estimate"], -2/(58*3))
        self.assertAlmostEqual(out["mean"]["Q"]["estimate"], 2/(58*3))
        self.assertEqual(out["filtered"]["D"]["estimate"], 0)

    def test_limits(self):
        self.assertEqual(decide(dict(lower=-.05, upper=.05), -.05, .05), "reproduced")
        self.assertEqual(decide(dict(lower=.05, upper=.09), -.05, .05), "stated")
        self.assertEqual(decide(dict(lower=-.1, upper=-.06), -.05, .05), "refuted")
        self.assertEqual(combine(["refuted", "stated"]), "refuted")
        self.assertEqual(combine(["reproduced", "stated"]), "stated")
        with self.assertRaises(ValueError):
            combine([])

    def test_second_opening_exception(self):
        hits = {p: np.zeros(N, dtype=bool) for p in USED}
        effects = {"primary": summarize(hits)}
        hits["248A"][:] = True
        effects["split"] = summarize(hits)
        claims = score("V", effects)
        self.assertEqual(claims["L204"]["status"], "refuted")
        self.assertEqual(claims["L209"]["status"], "reproduced")
        self.assertEqual(claims["L214"]["status"], "refuted")
        self.assertEqual(claims["L204"]["components"], 120)
        self.assertEqual(claims["L209"]["components"], 100)

    def test_unchanged_rows(self):
        effects = {o: summarize({p: np.zeros(N, dtype=bool) for p in USED}) for o in OPENINGS}
        results = [item for r in RULES for item in score(r, effects).values()]
        self.assertEqual(len(results), 25)
        self.assertEqual(sum(x["status"] == "refuted" for x in results), 2)

    def test_corruption(self):
        with TemporaryDirectory() as a, TemporaryDirectory() as b:
            for folder, val in ((a, b"A"), (b, b"B")):
                (Path(folder)/"U.json").write_bytes(b"{}")
                (Path(folder)/"U.bin.gz").write_bytes(gzip.compress(val))
            with self.assertRaisesRegex(ValueError, "U.bin.gz"):
                compare_files("U", Path(a), Path(b))


class AuditTests(TestCase):
    def test_all_schedules(self):
        from .audit import schedules
        from .schedule import HERE
        panels, pairs = schedules(HERE)
        self.assertEqual(sorted(panels), USED)
        self.assertEqual(sorted(pairs), [p.key for p in PAIRS])
        self.assertEqual(pairs["257A-248A"], ("257A", "248A", False, 3))

    def test_missing_pair(self):
        from .audit import schedules
        from .schedule import files
        with TemporaryDirectory() as tmp:
            for path, text in files().items():
                if path == "pairs.csv":
                    text = "\n".join(text.splitlines()[:-1])
                (Path(tmp)/path).write_text(text)
            with self.assertRaisesRegex(ValueError, "matched pairs"):
                schedules(Path(tmp))

    def test_known_transition_counts(self):
        from .audit import reconstruct
        start = np.zeros((2, 12), dtype=np.int8)
        private = np.full((240, 2), 13, dtype=np.int8)
        cuts = np.array([[.3]*18, [.6]*18])
        u = np.tile([.2, .8], (240, 1))
        record, curve, counts, hit = reconstruct(start, np.ones(2), private, cuts, u, (1,5,6,9))
        self.assertEqual(record, bytes([12, 29, 241, 0]))
        self.assertEqual(curve[11], (12, 1, 1))
        self.assertEqual((counts["time"], counts["sustained"]), (253, 1))
        np.testing.assert_array_equal(hit, [1, 0])

    def test_from_counts_and_from_rows(self):
        from .audit import audit_effects, audit_claims, schedules
        from .schedule import HERE
        _, pairs = schedules(HERE)
        hits = {p: np.arange(N) % (i+2) == 0 for i, p in enumerate(USED)}
        effects = audit_effects({k: v.astype(np.int8) for k, v in hits.items()}, pairs)
        self.assertEqual(summarize(hits), effects)
        both = {o: effects for o in OPENINGS}
        for rule in RULES:
            self.assertEqual(score(rule, both), audit_claims(rule, pairs, both))


class ExploratoryParity(TestCase):
    def test_exclusive_categories(self):
        from .parity import classify
        tape = np.zeros((4, 252), dtype=np.int8)
        tape[0, 12:24] = 1
        tape[1, 12:24:2] = 1
        tape[1, 13:24:2] = -1
        tape[2, 12:24:2] = 1
        tape[2, 37:49:2] = 1
        self.assertEqual(classify(tape), dict(hit=1, opposed_only=1,
                                               separate_only=1, incomplete=1))


class ReviewChecks(TestCase):
    def test_opposition_and_order(self):
        from .followups import categories
        tape = np.zeros((4, 252), dtype=np.int8)
        tape[[0, 2], 12:24] = [1, -1]*6
        tape[0, 36:48] = 1
        tape[1, 12:24] = 1
        tape[1, 36:48] = [1, -1]*6
        hit, ever, counts = categories(tape)
        np.testing.assert_array_equal(hit, [1,1,0,0])
        np.testing.assert_array_equal(ever, [1,1,1,0])
        self.assertEqual(counts, dict(ever_opposed=3, opposed_first_then_hit=1,
                                      hit_first_then_opposed=1, opposed_only=1))

    def test_opposition_among_gains(self):
        from .followups import transitions
        wide, narrow, opposed = np.array([[1,0,0,0], [1,1,1,0], [1,1,0,0]], dtype=bool)
        self.assertEqual(transitions(wide, narrow, opposed)["share"], .5)
        self.assertIsNone(transitions(wide, wide, opposed)["share"])

    def test_excluded_pairs(self):
        from .followups import compute
        rows = compute()["excluded.csv"].splitlines()[1:]
        self.assertEqual(len(rows), 100)
        self.assertEqual(len({tuple(row.split(",")[:4]) for row in rows}), 100)

"""E3c registration, assignment, endpoint and decision checks plus full replay."""

from copy import deepcopy
import unittest

import numpy as np

from eval.e2.model import NONE, advance, prestige
from eval.e3.model import ENTRY, FOLLOW, control_draws, remove
from .__main__ import verify
from .model import ARMS, BRANCHES, N, attributes, candidates, keys, redirect, run, start
from .score import (CLAIMS, cell, compare, first_events, frequencies, measure, pairing,
                    ranked, summarize, verdict)


def votes(v, n):
    x = [NONE]*N
    for i in [j for j in range(N) if j not in (v, 0)][:n]:
        x[i] = v
    return x


class Assignment(unittest.TestCase):
    def test_grid_stream_and_exclusions(self):
        self.assertEqual(len(set(keys())), 4800)
        for bad in ((N, 4999, "shared_1"), (20, 5000, "shared_1"), (N, 6200, "shared_1")):
            with self.assertRaises(ValueError):
                start(*bad)
        for seed in (5000, 5011, 6199):
            child = np.random.SeedSequence([N, seed], spawn_key=(3,))
            ids = sorted(set(range(N)) - {0, 12, 37})
            expected = np.random.default_rng(child).choice(ids, 2, replace=False)
            a, b = candidates(seed, 0, 12, 37)
            self.assertEqual([a, b], expected.tolist())
            self.assertEqual(len({a, b, 0, 12, 37}), 5)
        with self.assertRaises(ValueError):
            candidates(5000, 0, 0, 1)

    def test_only_the_recipient_changes(self):
        _, world, state, _ = start(N, 5000, "possession_1")
        ballot = [3, 2] + [0]*(N-2)
        live, post = remove(world, state._replace(targets=ballot), 0, [0.0]*N)
        branches = redirect(live, post, 1, 3, 4)
        for branch, target in zip(BRANCHES, (3, 4, 2, NONE), strict=True):
            w, s = branches[branch]
            self.assertEqual(w, live)
            self.assertEqual(s.models, post.models)
            self.assertEqual(s.desires, post.desires)
            self.assertEqual(s.targets, [NONE, target] + [NONE]*(N-2))
        self.assertEqual(post.targets[1], 2)
        for bad in ((2, 4), (0, 4), (1, 4), (4, 4)):
            with self.assertRaises(ValueError):
                redirect(live, post, 1, *bad)

    def test_post_repair_features_exclude_trigger_votes(self):
        _, world, state, _ = start(N, 5000, "shared_1")
        before = [3, 2] + [0]*(N-2)
        live, post = remove(world, state._replace(targets=before), 0, [0.0]*N)
        first = [3, 3, 4] + [NONE]*(N-3)
        a, b = attributes(live, post, [first, first, before], (3, 4))
        self.assertEqual((a["prior"], b["prior"]), (4, 2))
        self.assertEqual(a["prestige"], prestige(live, post.models)[3])
        self.assertEqual(b["degree"], len(set(world.neighbors[4]) - {0}))

    def test_no_second_chance_for_entry(self):
        inputs = start(*next(keys()))[0]
        exact = [NONE] + [0]*(N-1)
        abstain = [NONE, NONE] + [0]*(N-2)
        acc = [NONE, 2] + [0]*(N-2)
        for kind, hist in (("exact", [exact]), ("abstention", [abstain]),
                           ("miss", [[NONE]*N]*ENTRY)):
            row = measure(dict(**inputs, targets=hist, fork=None))
            self.assertEqual(row["entry"], kind)
            self.assertNotIn("gain_a", row)
            with self.assertRaises(ValueError):
                measure(dict(**inputs, targets=hist, fork={}))
        with self.assertRaises(ValueError):
            measure(dict(**inputs, targets=[abstain, acc], fork=None))
        with self.assertRaises(ValueError):
            summarize([])
        with self.assertRaises(ValueError):
            summarize([dict(**inputs, targets=[exact], fork=None)]*2)


class Outcomes(unittest.TestCase):
    def test_separate_early_leader_and_first_exact(self):
        path = [[NONE]*N]*(FOLLOW+1)
        path[1], path[2] = votes(2, 30), votes(2, 31)
        path[-1] = votes(3, 38)
        self.assertEqual(first_events(path, 0, 1, NONE),
                         dict(crossing=2, focus=2, hit=100, exact=3))
        path[1] = votes(4, 38)
        self.assertEqual(first_events(path, 0, 1, NONE)["exact"], 4)
        with self.assertRaises(ValueError):
            first_events(path[:-1], 0, 1, NONE)

    def test_missing_and_illegal_path(self):
        path = [[NONE]*N]*(FOLLOW+1)
        self.assertTrue(all(v is None for v in first_events(path, 0, 1, NONE).values()))
        with self.assertRaises(ValueError):
            first_events(path, 0, 1, 4)
        path[-1] = [NONE]+[0]*(N-1)
        with self.assertRaises(ValueError):
            first_events(path, 0, 1, NONE)

    def test_identity_partition(self):
        for outcomes, expected in [((2, 3), "both_follow"), ((3, 2), "reversed"),
                                   ((4, 4), "same"), ((4, 3), "other_switch"),
                                   ((None, 2), "only_b"), ((3, None), "only_a"),
                                   ((None, None), "neither")]:
            self.assertEqual(pairing(2, 3, *outcomes), expected)
        rows = [dict(a=0, b=1, other=2, holdout=3, x=i) for i in (0, 1, 2, 3, 4, None)]
        self.assertEqual(set(frequencies(rows, "x").values()), {1})

    def test_rank_reversal_and_attribute_ties(self):
        rows = [dict(a_prior=i, b_prior=j, gain_a=1, gain_b=-1)
                for i, j in [(0, 4), (8, 2), (0, 0)]]
        self.assertEqual(ranked(rows, "prior"), ([1, -1], [-1, 1]))

    def test_effect_and_tail_boundaries(self):
        self.assertEqual(compare("L25", [1]*16+[0]*24)["effect"], 20)
        self.assertTrue(compare("L25", [1]*16+[0]*24)["passed"])
        self.assertFalse(compare("L25", [1]*15+[0]*25)["passed"])
        self.assertTrue(compare("L27", [1]*10+[0]*90)["passed"])
        self.assertFalse(compare("L27", [1]*9+[0]*31)["passed"])
        self.assertFalse(compare("L27", [1]*10+[0]*91)["passed"])
        self.assertEqual(compare("L28", [0]*40)["p"], 1)

    def test_majority_and_coverage(self):
        t = compare("L26", [1]*20+[0]*20)
        self.assertEqual((t["wins"], t["ties"], t["losses"]), (20, 0, 20))
        self.assertFalse(t["passed"])
        self.assertFalse(compare("L26", [1]*21+[0]*19)["passed"])
        self.assertTrue(compare("L26", [1]*40)["passed"])
        small = compare("L26", [1]*39)
        self.assertIsNone(small["passed"])
        self.assertEqual(verdict([small, t]), "stated")
        _, tests = cell("shared_1", [])
        self.assertTrue(all(t["passed"] is None for t in tests))


class Evidence(unittest.TestCase):
    def test_reconstruct_coupled_draws_and_detect_edits(self):
        key = (N, 5002, "shared_2")
        record = run(key)
        _, world, state, rng = start(*key)
        for x in record["targets"]:
            state = advance(world, state, ARMS[key[2]], rng.random((N, 9)).tolist(),
                            require_shared=True)
            self.assertEqual(state.targets, x)
        row = measure(record)
        live, post = remove(world, state, row["victim"], control_draws(N, key[1])[1][0])
        draws = rng.random((FOLLOW, N, 9)).tolist()
        for branch, path in record["fork"]["paths"].items():
            s = post._replace(targets=path[0])
            for t, d in enumerate(draws, 1):
                s = advance(live, s, ARMS[key[2]], d, require_shared=True)
                self.assertEqual(s.targets, path[t])
        for name in ("trigger", "state", "features", "a", "paths"):
            bad = deepcopy(record)
            f = bad["fork"]
            if name == "features":
                f[name][0]["prior"] += 1
            elif name == "a":
                f["a"] = f["b"]
            elif name == "paths":
                f[name].pop("erase")
            else:
                f[name]["targets"][row["holdout"]] = NONE
            with self.assertRaises(ValueError):
                measure(bad)

    def test_registered_replay(self):
        r = verify(replay=True)
        self.assertEqual((r["trials"], len(r["cells"]), len(r["checks"])), (4800, 4, 32))
        self.assertEqual(r["eligible"], sum(c["coverage"]["accusation"] for c in r["cells"]))
        for c in r["cells"]:
            n = c["coverage"]["accusation"]
            self.assertEqual(sum(c["coverage"].values()), 1200)
            self.assertEqual(sum(c["identities"].values()), n)
            for t in c["events"].values():
                self.assertEqual(sum(t["focus"].values()), n)
                self.assertEqual(sum(t["exact"].values()), n)
                self.assertLessEqual(t["focus"]["none"], t["exact"]["none"])
        for claim in CLAIMS:
            tests = [t for t in r["checks"] if t["claim"] == claim]
            self.assertEqual(len(tests), 4 if claim in ("L25", "L26") else 8)
            self.assertEqual(r["verdicts"][claim], verdict(tests))
            for t in tests:
                self.assertEqual(t["observations"], t["wins"]+t["ties"]+t["losses"])


class ExploratoryChecks(unittest.TestCase):
    def test_same_target_across_controls(self):
        import csv
        from eval.paired_archive import LEDGER
        from .__main__ import ROOT
        from .followup import identities, minimum_wins

        with (ROOT / LEDGER).open(newline="") as f:
            groups = identities(csv.DictReader(f))
        for c in groups.values():
            self.assertEqual(c["paired"], c["both"] + c["one"] + c["neither"])
            self.assertLessEqual(c["all_four"], c["also_erase"])
            self.assertLessEqual(c["also_erase"], c["same"])
        fields = ("eligible", "paired", "both", "one", "neither", "same", "also_erase", "all_four")
        self.assertEqual(tuple(groups["possession_2"][k] for k in fields),
                         (515, 428, 232, 104, 92, 86, 74, 57))
        self.assertEqual(minimum_wins(428), 246)
        for k in (245, 246):
            self.assertEqual(compare("L26", [1]*k + [0]*(428-k))["passed"], k == 246)

    def test_missing_and_zero_ids(self):
        from .followup import identities

        row = dict(arm="x", entry="accusation", name_a_exact="0", name_b_exact="0",
                   a="0", b="1", original_exact="0", erase_exact="0")
        c = identities([row, dict(row, name_a_exact="", name_b_exact=""),
                        dict(row, name_a_exact=""), dict(row, entry="miss")])["x"]
        self.assertEqual((c["eligible"], c["paired"], c["one"], c["all_four"]), (3, 1, 1, 1))

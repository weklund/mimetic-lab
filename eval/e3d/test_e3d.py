"""Regression checks for assignment, forecasts, first targets and exact decisions."""

from copy import deepcopy
from fractions import Fraction
from math import comb
import unittest

import numpy as np

from eval.e2.model import NONE, State, World, advance
from eval.e3.model import FOLLOW, control_draws, remove
from .__main__ import verify
from .model import (ARMS, FORECASTS, N, PRIMARY, choices, exact, forecasts,
                    keys, run, start, stream, sweep)
from .score import (CLAIMS, classify, decision, endpoint, measure, observe, summarize)


def hit(target, v=0):
    return [NONE if i in (target, v) else target for i in range(N)]


def fixture():
    v, h, w = 0, 1, 2
    _, world, state, _ = start(N, 7000, PRIMARY)
    ballot = hit(v, v)
    ballot[h] = w
    live, post = remove(world, state._replace(targets=ballot), v, control_draws(N, 7000)[1][0])
    return live, post


class Assignment(unittest.TestCase):
    def test_grid(self):
        grid = list(keys())
        self.assertEqual(len(set(grid)), len(grid))
        self.assertEqual(len(grid), 4400)
        for arm in ARMS:
            end = 10200 if arm == PRIMARY else 7400
            self.assertEqual([s for n, s, a in grid if a == arm and n == 40],
                             list(range(7000, end)))
        for bad in ((40, 6999, PRIMARY), (40, 7400, "shared_1"), (40, 10200, PRIMARY),
                    (20, 7000, PRIMARY), (40, 7000, "other")):
            with self.assertRaises(ValueError):
                start(*bad)
        with self.assertRaises(ValueError):
            summarize([])

    def test_independent_streams(self):
        expected = np.random.SeedSequence([N, 7000]).spawn(5)
        for i in (3, 4):
            np.testing.assert_array_equal(stream(7000, i).random(15),
                                          np.random.default_rng(expected[i]).random(15))

    def test_legal_choices(self):
        for v, h in ((0, 1), (39, 6), (10, 0)):
            ids = choices(v, h)
            self.assertEqual(len(set(ids)), 39)
            self.assertEqual(ids, sorted(set(range(-1, N)) - {v, h}))

    def test_attributes_and_cutoff_ties(self):
        # 1 and 2 desire one another's objects. Person 3 wants the first.
        holders = [1, 2, NONE]
        world = World([[] for _ in range(N)], holders, [0, 1, 1] + [0]*(N-3))
        desires = [NONE, 1, 0, 0] + [2]*(N-4)
        models = [NONE]*N
        old = [NONE, 3, 3] + [NONE]*(N-3)
        args = world, models, desires, [old, old], 7000
        f = forecasts(*args, PRIMARY)
        self.assertEqual(f["values"]["rivals"][:4], [0, 2, 1, 1])
        self.assertEqual(f["values"]["prior"][3], 4)
        self.assertEqual(f["ranked"]["prior"][0], 3)
        self.assertEqual(f["ranked"]["degree"], f["order"])
        self.assertEqual(set(f["ranked"]["high"][:2]), {1, 2})
        self.assertEqual(set(f["ranked"]["low"][-2:]), {1, 2})
        self.assertTrue(all(f["ties"].values()))
        self.assertEqual(forecasts(*args, "shared_2")["values"]["rivals"], [0]*N)
        desires[1] = 0  # The holder must also want that object.
        self.assertEqual(forecasts(*args, "shared_2")["values"]["rivals"][:4], [0, 2, 1, 1])
        models[2:4] = [1, 1]  # Prestige gap now exceeds one.
        self.assertEqual(forecasts(*args, PRIMARY)["values"]["rivals"], [0]*N)

    def test_sweep_against_separate_paths(self):
        world, post = fixture()
        before = deepcopy((world, post))
        paths = sweep(world, post, 0, 1, PRIMARY, stream(7000, 4))
        self.assertEqual([p["recipient"] for p in paths], [NONE, *range(2, N)])
        for p in paths:
            rng = stream(7000, 4)
            votes = [NONE]*N
            votes[1] = p["recipient"]
            state = State(post.models, post.desires, votes)
            self.assertEqual(votes, p["ballots"][0])
            for ballot in p["ballots"][1:]:
                state = advance(world, state, ARMS[PRIMARY], rng.random((N, 9)).tolist())
                self.assertEqual(state.targets, ballot)
        observe(paths, 0, 1)
        self.assertEqual((world, post), before)


class Outcomes(unittest.TestCase):
    def test_target_zero_and_target_vote(self):
        votes = hit(0, 1)
        votes[0] = 2
        self.assertEqual(exact(votes), 0)
        self.assertEqual(endpoint([[NONE]*N, votes], 1, 2, NONE), (0, 1))
        votes[2] = NONE
        self.assertIsNone(exact(votes))

    def test_first_hit_and_miss(self):
        empty = [NONE]*N
        self.assertEqual(endpoint([empty]*FOLLOW + [hit(3)], 0, 1, NONE), (3, FOLLOW))
        self.assertEqual(endpoint([empty]*(FOLLOW+1), 0, 1, NONE), (None, None))
        for paths in ([empty, hit(2), hit(3)], [empty, empty], [empty, hit(0, 0)],
                      [empty, [0]*N], [empty]*(FOLLOW+2)):
            with self.assertRaises(ValueError):
                endpoint(paths, 0, 1, NONE)

    def test_invariance_requires_every_hit(self):
        for ids, kind in (([None]*39, "no_hits"), ([0]*38+[None], "partial"),
                          ([2]*38+[1], "different"), ([0]*39, "invariant")):
            result = classify(ids)
            self.assertEqual(result["kind"], kind)
            self.assertEqual(result["target"], 0 if kind == "invariant" else None)
        self.assertEqual(classify([2]*38+[1])["largest"], 38)

    def test_every_recipient_exactly_once(self):
        paths = [dict(recipient=j, ballots=[[NONE, j]+[NONE]*38, hit(1)])
                 for j in choices(0, 1)]
        self.assertEqual(observe(paths, 0, 1)["target"], 1)  # Accuser is eligible.
        for bad in (paths[:-1], paths[::-1], paths[1:]+[paths[1]]):
            with self.assertRaises(ValueError):
                observe(bad, 0, 1)

    def test_corrupt_fork(self):
        record = next(r for r in (run(k) for k in keys()) if r["fork"])
        measure(record)
        for field in ("paths", "forecasts", "repeat", "state"):
            bad = deepcopy(record)
            f = bad["fork"]
            if field == "paths":
                f["paths"][0]["ballots"][0][0] = 0
            elif field == "forecasts":
                f["forecasts"]["ranked"]["low"].reverse()
            elif field == "repeat":
                f["repeat"] = [] if f["repeat"] is None else None
            else:
                f["state"]["models"].clear()
            with self.assertRaises(ValueError):
                measure(bad)


class Decisions(unittest.TestCase):
    def test_coverage_and_margins(self):
        for claim in CLAIMS:
            self.assertEqual(decision(claim, 39, 39)["status"], "stated")
            self.assertEqual(decision(claim, 0, 0)["p"], 1)
            self.assertEqual(decision(claim, 40, 40)["status"], "reproduced")
        self.assertFalse(decision("L30", 2, 40)["margin"])
        self.assertTrue(decision("L31", 10, 40)["margin"])
        self.assertFalse(decision("L36", 20, 40)["margin"])
        self.assertEqual(decision("L31", 10, 40)["status"], "refuted")

    def test_exact_tails(self):
        for k, p in (("L30", Fraction(1, 20)), ("L31", Fraction(5, 39)), ("L36", Fraction(1, 2))):
            for wins in (0, 5, 10, 11, 20, 21, 28, 40):
                tail = sum(comb(40, j)*p**j*(1-p)**(40-j) for j in range(wins, 41))
                result = decision(k, wins, 40)
                self.assertEqual(float(tail), result["p"])
                self.assertEqual(result["status"] == "reproduced",
                                 result["margin"] and 140*tail <= 1)

    def test_registered_replay(self):
        r = verify(replay=True)
        self.assertEqual(r["trials"], 4400)
        self.assertEqual([t["claim"] for t in r["checks"]], list(CLAIMS))
        for c in r["cells"].values():
            self.assertEqual(sum(c["coverage"].values()), c["starts"])
            m, common = c["coverage"]["accusation"], c["outcomes"]["invariant"]
            self.assertEqual(m, sum(c["outcomes"].values()))
            self.assertEqual(sum(c["roles"].values()), common)
            self.assertEqual(sum(c["repeats"].values()), common)
            self.assertEqual(c["paths"], 39*(m + common))
            self.assertLessEqual(c["updates"], FOLLOW*c["paths"])
            self.assertEqual(set(c["forecasts"]), set(FORECASTS.values()))
        main = r["cells"][PRIMARY]
        self.assertEqual(r["checks"][0]["observations"], main["coverage"]["accusation"])
        for t in r["checks"][1:]:
            self.assertEqual(t["observations"], main["outcomes"]["invariant"])


class ExploratoryTies(unittest.TestCase):
    def test_cutoff_and_direction(self):
        from .ties import position

        scores = dict(enumerate([9, 8, 7, 6, 4, 4, 4, 1]))
        self.assertEqual(position(scores, 0, False), (1, 1))
        self.assertEqual(position(scores, 4, False), (5, 7))
        self.assertEqual(position(scores, 4, True), (2, 4))
        self.assertEqual(position(scores, 7, True), (1, 1))

    def test_recount_bounds(self):
        from .ties import audit

        summary = audit()
        for c in summary.values():
            self.assertLessEqual(c["unique_first"], c["certain"])
            self.assertLessEqual(c["certain"], c["observed"])
            self.assertLessEqual(c["observed"], c["possible"])
        self.assertEqual(dict(summary["rivals"]),
                         dict(certain=53, observed=54, possible=57, unique_first=41))


class ReviewFollowup(unittest.TestCase):
    def test_demand_excludes_self_and_vacancy(self):
        from .followup import demand

        world = dict(holders=[0, 1, NONE], bonus=[1, 1, 0, 0, 0, 0])
        state = dict(desires=[0, 1, 0, 2, 2, 2], models=[NONE, 0, 0, 0, NONE, NONE])
        order = list(reversed(range(6)))
        self.assertEqual(demand(world, state, order, None), [0, 5, 4, 3, 2])
        self.assertEqual(demand(world, state, order, 1), order[:5])

    def test_uniform_cutoff(self):
        from fractions import Fraction
        from .followup import distribution, tie_probability

        scores = dict(enumerate([1, 2, 3, 4, 5, 5, 5, 6]))
        ps = [tie_probability(scores, i) for i in (0, 4, 7)]
        self.assertEqual(ps, [1, Fraction(1, 3), 0])
        self.assertEqual(distribution(ps), [0, Fraction(2, 3), Fraction(1, 3), 0])

    def test_fixed_archive(self):
        from .followup import recount

        counts, threshold, expected, passing = recount()
        self.assertEqual((counts["owner"], counts["degree"], threshold), (57, 19, 15))
        for name, ref in (("raw", [51, 3, 1, 3]), ("eligible", [54, 0, 0, 4])):
            self.assertEqual([counts[name, a, b] for a in (1, 0) for b in (1, 0)], ref)
        self.assertAlmostEqual(float(expected), 16.27071817)
        self.assertAlmostEqual(float(passing), .837033353)

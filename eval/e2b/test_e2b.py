"""Independent boundary examples plus a deterministic replay of all E2b votes."""

import unittest

from eval.e2.model import NONE, Rules, State, World, advance, rivalry
from .__main__ import verify
from .followup import exact_target, identities
from .model import ARMS, ROUNDS, SEEDS, SIZES, inputs, keys, start
from .score import compare, measure, sign_test, summarize, trajectory


def votes(n, target, count):
    row = [NONE] * n
    for i in [j for j in range(n) if j != target][:count]:
        row[i] = target
    return row


class Design(unittest.TestCase):
    def test_grid_and_pairing(self):
        self.assertEqual((SIZES, list(SEEDS)), ((20, 40), list(range(1000, 1100))))
        self.assertEqual(len(set(keys())), 1600)
        for n in SIZES:
            world, first, rng = start(n, 1000, "possession_1")
            updates = rng.random((n, 9)).tolist()
            held = set(world.holders)
            for arm, rules in ARMS.items():
                w, s, draws = start(n, 1000, arm)
                self.assertEqual((w, s.models, s.targets), (world, first.models, [NONE] * n))
                self.assertEqual(draws.random((n, 9)).tolist(), updates)
                self.assertEqual(rules.gamma, int(arm[-1]))
                self.assertEqual(rules.alpha, 0 if arm.startswith(("fixed", "blocked")) else .15)
                if arm.startswith(("blocked", "delayed")):
                    self.assertTrue(all(s.desires[h] != obj for obj, h in enumerate(w.holders)))
                    self.assertTrue(all(s.desires[i] == first.desires[i]
                                        for i in range(n) if i not in held))
                    self.assertEqual(s.desires, start(n, 1000, "blocked_2")[1].desires)
                else:
                    self.assertEqual(s.desires, first.desires)

    def test_require_shared_gates_both_directions_before_copying(self):
        w = World([[1], [0]], [0, 1], [1, 1])
        s = State([1, 0], [1, 0], [NONE, NONE])
        draws = [[.9] * 9 for _ in range(2)]
        draws[1][3:5] = [0, 0]
        self.assertEqual(rivalry(w, s, [2, 2], Rules(), draws), [1, 0])
        draws[0][2] = 0  # Holder copies the other person's desire this round.
        after = advance(w, s, Rules(), draws, require_shared=True)
        self.assertEqual(after.desires, [0, 0])
        self.assertEqual(after.targets, [NONE, NONE])
        self.assertEqual(advance(w, after, Rules(), draws, require_shared=True).targets, [1, 0])

    def test_fixed_and_blocked_require_empty_history_without_match(self):
        key = (20, 1001, "blocked_2")
        w, s, _ = start(*key)
        record = inputs(*key, w, s)
        empty = [[NONE] * 20] * ROUNDS
        self.assertIsNone(measure(dict(**record, targets=empty))["onset"])
        with self.assertRaises(ValueError):
            measure(dict(**record, targets=empty[:-1] + [votes(20, 1, 1)]))
        with self.assertRaises(ValueError):
            measure({**record, "targets": empty, "rules": {}})
        with self.assertRaises(ValueError):
            summarize([dict(**record, targets=empty)] * 2)
        with self.assertRaises(ValueError):
            summarize([])


class Observation(unittest.TestCase):
    def test_exact_including_final_round_and_free_victim(self):
        near = votes(40, 0, 38)
        exact = votes(40, 0, 39)
        exact[0] = 17
        history = [near] * ROUNDS
        miss = trajectory(40, history)
        self.assertEqual((miss["wait"], miss["hit"]), (600, None))
        history[-1] = exact
        hit = trajectory(40, history)
        self.assertEqual((hit["wait"], hit["hit"], hit["victim"]), (599, 600, 0))
        history[0] = votes(40, 11, 39)
        early = trajectory(40, history)
        self.assertEqual((early["wait"], early["victim"], early["accelerates"]), (0, 11, False))
        for bad in (history[:-1], history + [exact], history[:-1] + [[0]*40]):
            with self.assertRaises(ValueError):
                trajectory(40, bad)

    def test_lock_lowest_tied_leader_even_if_another_wins(self):
        # ID 3 appears first. ID 2 wins the tie and later loses the lead.
        history = [[NONE] * 20] * ROUNDS
        history[0] = [3, 3, 3, 2, 3, 2, 2, 2] + [NONE] * 12
        history[1] = votes(20, 5, 19)
        history[2] = votes(20, 2, 6)
        history[4] = votes(20, 2, 9)
        row = trajectory(20, history)
        self.assertEqual((row["leader"], row["anchor"], row["victim"]), (2, 1, 5))
        self.assertEqual((row["gain1"], row["gain2"], row["accelerates"]), (2, 3, True))

    def test_window_boundaries_and_strict_gains(self):
        for mid, end, passes in [(6, 9, True), (6, 8, False), (4, 8, False), (3, 8, False)]:
            h = [votes(20, 1, 3)] * ROUNDS
            h[-5], h[-3], h[-1] = (votes(20, 1, x) for x in (4, mid, end))
            row = trajectory(20, h)
            self.assertEqual((row["anchor"], row["accelerates"]), (596, passes))
            late = trajectory(20, [h[0]] + h[:-1])
            self.assertEqual((late["anchor"], late["window"], late["accelerates"]),
                             (597, False, False))
        absent = trajectory(40, [votes(40, 0, 7)] * ROUNDS)
        self.assertIsNone(absent["anchor"])
        self.assertFalse(absent["accelerates"])


class Scoring(unittest.TestCase):
    def test_exact_tail_and_ties(self):
        self.assertEqual(sign_test(0, 0), (1, False))
        self.assertEqual(sign_test(7, 0), (1/128, False))
        self.assertEqual(sign_test(8, 0), (1/256, True))
        self.assertEqual(sign_test(9, 1), (11/1024, False))

    def test_material_boundaries_and_separate_tests(self):
        linear = [dict(wait=100, accelerates=False)] * 100
        for wait, gains, passes in ((80, 10, True), (81, 9, False)):
            sq = [dict(wait=wait, accelerates=i < gains) for i in range(100)]
            self.assertEqual(compare("L13", linear, sq)["passed"], passes)
            self.assertEqual(compare("L14", linear, sq)["passed"], passes)
        # A large change in one pair cannot satisfy the direction test.
        sq = [dict(wait=0)] + [dict(wait=1)] * 99
        single = compare("L13", [dict(wait=600)] + sq[1:], sq)
        self.assertTrue(single["material"])
        self.assertFalse(single["passed"])
        self.assertEqual(single["ties"], 99)
        with self.assertRaises(ValueError):
            compare("L13", linear, sq[:-1])

    def test_replay_all_trajectories(self):
        result = verify(replay=True)
        self.assertEqual(result["trials"], 1600)
        self.assertEqual(len(result["cells"]), 16)
        self.assertEqual(len(result["checks"]), 8)
        for claim in ("L13", "L14"):
            checks = [x for x in result["checks"] if x["claim"] == claim]
            self.assertEqual(len(checks), 4)
            self.assertEqual(result["passed"][claim], all(c["passed"] for c in checks))
            for c in checks:
                self.assertEqual(c["wins"] + c["ties"] + c["losses"], 100)
        for cell in result["cells"]:
            self.assertLessEqual(cell["accelerating"], cell["windows"])
            if cell["arm"] == "blocked_2":
                self.assertEqual((cell["hostile"], cell["hits"], cell["windows"]), (0, 0, 0))

    def test_exploratory_identities(self):
        self.assertIsNone(exact_target([NONE, 0, 0, NONE, 0]))
        self.assertEqual(exact_target([1, 0, 0, 0, 0]), 0)
        self.assertEqual(exact_target([1, NONE, 1, 1, 1]), 1)
        counts = identities()
        for rule, expected in (("possession", (400, 334, 181, 85)),
                               ("shared", (400, 366, 50, 134)),
                               ("all", (800, 700, 231, 219))):
            self.assertEqual(tuple(counts[rule][k] for k in
                                   ("runs", "hits", "mismatch", "later_different")), expected)

import unittest
from itertools import product
from math import inf

from eval.m6j.model import matchings

from .followup import joint_errors, records
from .ledger import Ledger, REQUIRED
from .model import Questions, bits, observations, targets, universe
from .solver import Solver, canonical
from .stress import faults, stress


def brute_force(rows, available, depth):
    """Depth feasibility with explicit question removal, independent of Solver."""
    if len({label for _, label in rows}) == 1:
        return True
    if not depth:
        return False
    for q in available:
        yes = [(a, v) for a, v in rows if a & q]
        no = [(a, v) for a, v in rows if not a & q]
        if yes and no and all(brute_force(g, available - {q}, depth - 1) for g in (yes, no)):
            return True
    return False


class Plans(unittest.TestCase):
    def test_exhaustive_small_trees(self):
        for shape in ((1, 1), (1, 2), (2, 1)):
            for report in matchings(shape):
                worlds = tuple(universe(shape, report))
                q = Questions(shape, worlds)
                labels = targets(shape, worlds, (1, 0), (2, 4))
                for values in labels.values():
                    solver = Solver(q.answers, values)
                    for seen, total, state in observations(shape, worlds):
                        if not state:
                            continue
                        rows = [(q.answers[i], values[i]) for i in state]
                        for mask in q.menus(seen).values():
                            qs = set(bits(mask))
                            cost = next((n for n in range(len(qs) + 1)
                                         if brute_force(rows, qs, n)), inf)
                            self.assertEqual(solver.costs(state, mask)[1], cost)
                    solver.replay()

    def test_adaptive_branching_and_impossibility(self):
        # Read bit 0, then bit 1 or bit 2 depending on the answer.
        answers = tuple(range(8))
        values = tuple(bool(a & (4 if a & 1 else 2)) for a in answers)
        solver = Solver(answers, values)
        self.assertEqual(solver.costs(answers, 7), (3, 2))
        self.assertEqual(solver.costs(answers, 5), (inf, inf))
        self.assertEqual(solver.costs((0, 1), 0), (0, 0))
        with self.assertRaises(ValueError):
            solver.costs((), 7)
        solver.replay()

    def test_canonical_preserves_partition(self):
        self.assertEqual(canonical(("N", "F", "F", "M")), (0, 1, 1, 2))
        self.assertEqual(canonical((0, -1, -1, 2)), (0, 1, 1, 2))

    def test_hidden_identity_and_visible_difference(self):
        shape, report = (1, 1), ((0, 1),)
        worlds = tuple(universe(shape, report))
        self.assertEqual(len(worlds), 8)  # 4 false, 2 clean, 2 changes
        q = Questions(shape, worlds)
        state = tuple(i for i, w in enumerate(worlds) if w.x == (1, 0))
        self.assertEqual({worlds[i].kind for i in state}, {"C", "F"})
        menus = q.menus((1, 0))
        self.assertEqual(menus, {"D": 0, "I": 1, "B": 1})
        solver = Solver(q.answers, tuple(w.kind for w in worlds))
        self.assertEqual(solver.costs(state, menus["I"]), (1, 1))
        self.assertEqual(solver.costs(state, menus["D"]), (inf, inf))

    def test_all_observations_and_identity_bits(self):
        for shape in product((1, 2), repeat=2):
            for report in matchings(shape):
                worlds = tuple(universe(shape, report))
                q = Questions(shape, worlds)
                self.assertEqual(len(q.edges), shape[0] * shape[1])
                for i, w in enumerate(worlds):
                    pairs = tuple(edge for j, edge in enumerate(q.edges) if q.answers[i] & 1 << j)
                    self.assertEqual(pairs, w.truth)
                    self.assertEqual(tuple(int(bool(q.answers[i] & b)) for b in q.flags), w.x)
                observed = {(seen, total, i) for seen, total, state in observations(shape, worlds)
                            for i in state}
                expected = set()
                for i, w in enumerate(worlds):
                    for mask in product((0, 1), repeat=sum(shape)):
                        seen = tuple(z if show else None for z, show in zip(w.x, mask))
                        for total in (None, sum(w.x)):
                            expected.add((seen, total, i))
                self.assertEqual(observed, expected)

    def test_zero_sign_and_zero_weight(self):
        worlds = tuple(universe((1, 1), ()))
        labels = targets((1, 1), worlds, (1, 0), (6, 0))
        self.assertEqual(set(labels["sign"]), {0, 1})
        self.assertEqual(set(labels["score"]), {0, 18})


class Errors(unittest.TestCase):
    def test_flip_neighborhoods(self):
        answers = (0, 1, 2, 7)
        state = tuple(range(4))
        for mask in range(8):
            rows = list(faults(state, mask, answers))
            self.assertEqual(len(rows), len(state) * mask.bit_count())
            for i, bit, exact, cautious in rows:
                distances = [((answers[i] ^ bit ^ a) & mask).bit_count() for a in answers]
                self.assertEqual(set(exact), {j for j, d in enumerate(distances) if d == 0})
                self.assertEqual(set(cautious), {j for j, d in enumerate(distances) if d <= 1})
                self.assertIn(i, cautious)

    def test_strict_reversal_excludes_zero_and_contradictions(self):
        labels = {"class": ("N", "C", "F"), "score": (1, -1, 0), "sign": (1, -1, 0)}
        cases = [(0, 1, exact, (0, 1, 2)) for exact in ((1,), (1, 2), (2,), ())]
        counts = stress(cases, "I", labels, None, None, Ledger(), {})
        self.assertEqual(counts["reversals"], 1)
        self.assertEqual(counts["wrong_score"], 2)
        self.assertEqual(counts["wrong_class"], 2)
        self.assertEqual(counts["contradictions"], 1)

    def test_missing_witness_refutes(self):
        ledger = Ledger()
        for number in range(942, 954):
            ledger.check(number, True, {})
        for key in REQUIRED.keys() - {"adaptive_joint"}:
            ledger.witness(key, {})
        rows, examples = ledger.finish()
        self.assertEqual(examples["missing"], ["adaptive_joint"])
        self.assertEqual([r["claim"] for r in rows if r["status"] == "refuted"], ["L951"])


class Followup(unittest.TestCase):
    def test_multiple_favorable_answers_count_as_one_record(self):
        # One hidden flag and two clear possible partners. Either match fixes it.
        worlds = tuple(universe((1, 2), ()))
        q = Questions((1, 2), worlds)
        state = tuple(i for i, w in enumerate(worlds) if w.x[1:] == (0, 0))
        labels = targets((1, 2), worlds, (0, 0), (3, 3))
        c = records(state, q.menus((None, 0, 0)), q.answers, labels)
        self.assertEqual((c["ambiguous"], c["favorable"], c["branches"]), (1, 1, 2))
        self.assertEqual(c["guaranteed"], 0)

    def test_need_both_with_unknown_stability(self):
        worlds = tuple(universe((1, 1), ((0, 1),)))
        q = Questions((1, 1), worlds)
        labels = targets((1, 1), worlds, (0, 0), (3, 3))
        for seen, total, state in observations((1, 1), worlds):
            if total is None:
                c = records(state, q.menus(seen), q.answers, labels)
                self.assertEqual(c["both"], None in seen)
                self.assertEqual(c["clean_change"], c["both"])

    def test_total_checks_flags_but_not_identity(self):
        worlds = tuple(universe((1, 1), ()))
        q = Questions((1, 1), worlds)
        state = tuple(i for i, w in enumerate(worlds) if sum(w.x) == 0)
        labels = targets((1, 1), worlds, (0, 0), (3, 3))
        trials = faults(state, q.menus((None, None))["B"], q.answers)
        counts = joint_errors(trials, q.identity, labels)
        self.assertEqual(counts["identity"], {"trials": 2, "class_only": 2})
        self.assertEqual(counts["marker"], {"trials": 4, "contradictions": 4})

    def test_overlapping_errors_count_once(self):
        labels = {"class": ("N", "C", "N", "N"), "score": (0, 1, 1, 0)}
        trials = [(0, 2, (i,), ()) for i in (1, 2, 3)]
        self.assertEqual(joint_errors(trials, 1, labels)["marker"],
                         {"trials": 3, "both_wrong": 1, "score_only": 1, "neither_wrong": 1})


if __name__ == "__main__":
    unittest.main()

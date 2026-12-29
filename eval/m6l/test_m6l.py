from itertools import combinations, product
import unittest

from .exact import (PAIRS, SIZES, columns, compatible, directional, distinct, erase, laws,
                    loss_tests, protected, separated, survives)
from .screen import GATES, ROUTES, decide


def fixture(default="?"):
    return [dict(route=name, quarantine="no", **dict.fromkeys(GATES, default))
            for name in ROUTES]


class Screen(unittest.TestCase):
    def test_decisions_and_priority(self):
        rows = fixture()
        self.assertEqual(decide(rows, True), "suspend P1")
        rows[0].update(event="Y", roster="Y")
        self.assertEqual(decide(rows, True), "prospective design")
        self.assertEqual(decide(rows, False), "suspend P1")
        rows[1].update(dict.fromkeys(GATES, "Y"))
        self.assertEqual(decide(rows, False), "planning review")
        rows[1]["access"] = "N"
        self.assertEqual(decide(rows, True), "prospective design")

    def test_quarantine_overrides_a_positive_review(self):
        rows = fixture("Y")
        for row in rows:
            row["quarantine"] = "yes"
        self.assertEqual(decide(rows, True), "suspend P1")
        rows[-1]["quarantine"] = "no"
        self.assertEqual(decide(rows, True), "planning review")

    def test_unknown_never_promotes(self):
        for gate in GATES:
            rows = fixture()
            rows[0].update(dict.fromkeys(GATES, "Y"))
            rows[0][gate] = "?"
            self.assertNotEqual(decide(rows, True), "planning review")

    def test_incomplete_or_malformed_ledger_fails(self):
        for change in ({"D": ""}, {"W": "maybe"}, {"quarantine": "?"}, {"extra": "Y"}):
            rows = fixture()
            rows[0].update(change)
            with self.assertRaises(ValueError):
                decide(rows, True)
        with self.assertRaises(ValueError):
            decide(fixture()[:-1], True)
        rows = fixture()
        rows[0] = rows[1]
        with self.assertRaises(ValueError):
            decide(rows, True)


class Distributions(unittest.TestCase):
    def test_uniform_fallback(self):
        self.assertTrue(compatible((0, 0), (1, 1)))
        self.assertEqual(laws((0, 0)), laws((1, 1)))
        self.assertFalse(directional((0, 0), (1, 1)))
        self.assertTrue(separated((1, 0), (0, 1)))
        self.assertFalse(separated((None, None), (1, 0)))

    def test_interval_result_against_every_completion(self):
        for n in SIZES:
            partial = tuple(product((None, 0, 1), repeat=n))
            for a, b in product(partial, repeat=2):
                expected = any(all(p[i] > q[i] for p in laws(x) for q in laws(y))
                               for x, y in ((a, b), (b, a)) for i in range(n))
                self.assertEqual(directional(a, b), expected)

    def test_pair_reduction_against_direct_deletions(self):
        for n in (2, 3):
            for frame in product(columns(n), repeat=4):
                reduced = [loss_tests(frame[i], frame[j]) for i, j in PAIRS]
                direct_cells = all(distinct(frame[:j] + (erase(frame[j], (i,)),) + frame[j+1:])
                                   for i, j in product(range(n), range(4)))
                direct_rows = all(distinct(tuple(erase(c, (i,)) for c in frame)) for i in range(n))
                self.assertEqual(all(x for x, _ in reduced), direct_cells)
                self.assertEqual(all(y for _, y in reduced), direct_rows)

    def test_report_examples(self):
        short = ((0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1))
        self.assertTrue(distinct(short))
        self.assertFalse(separated(short[0], erase(short[1], (2,))))
        frame = ((0, 0, 0, 1), (0, 0, 1, 0), (0, 1, 0, 0), (1, 0, 1, 1))
        self.assertTrue(all(loss_tests(frame[i], frame[j])[0] for i, j in PAIRS))
        uniform = laws((0, 0, 0, 0))
        for col in frame[2:]:
            self.assertTrue(uniform <= laws(erase(col, (1,))))

    def test_origin_matters_more_than_file_count(self):
        frame = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0))
        self.assertTrue(survives(frame, ((0, 1),) * 3))
        self.assertFalse(survives(frame, ((0, 0),) * 3))

    def test_all_individual_backup_failures(self):
        frame = tuple(tuple(int(i == j) for i in range(4)) for j in range(4))
        for k in range(5):
            for backup in combinations(range(4), k):
                # Delete each physical source in turn. Origin -1 is the primary.
                reduced = []
                for lost in (-1, *backup):
                    missing = tuple(i for i in range(4) if lost == -1 and i not in backup)
                    reduced.append(tuple(erase(c, missing) for c in frame))
                self.assertEqual(protected(frame, backup), all(map(distinct, reduced)))


if __name__ == "__main__":
    unittest.main()

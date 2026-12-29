"""Independent rational oracle for small rosters and boundary regressions."""

from fractions import Fraction
from itertools import product
import unittest

from .exact import column, compatible, contrast, laws, pairs, quotas, require
from .__main__ import check_map, check_report


def direct(flags):
    """Use tuples of bits, no masks, fallback deduplication or integer units."""
    for bits in product(*[("0", "1") if x == "?" else (x,) for x in flags]):
        total = bits.count("1")
        if total:
            yield tuple(Fraction(int(x), total) for x in bits)
        else:
            yield (Fraction(1, len(flags)),) * len(flags)


def direct_gap(left, right):
    # Take the worst completion pair separately for each signed coordinate.
    best = Fraction(0)
    for i in range(len(left[0])):
        values = [a[i] - b[i] for a in left for b in right]
        best = max(best, min(values), -max(values))
    return best


class SeparationTests(unittest.TestCase):
    def test_all_small_completion_pairs(self):
        for n in range(1, 5):
            unit, vectors = laws(n)
            cases = []
            for bits in product("01?", repeat=n):
                flags = "".join(bits)
                a = column(flags, vectors)
                left = list(direct(flags))
                self.assertEqual(set(left), {tuple(Fraction(x, unit) for x in v)
                                             for v in a.possible})
                cases.append((a, left))
            for a, left in cases:
                for b, right in cases:
                    same = any(x == y for x in left for y in right)
                    self.assertEqual(compatible(a, b), same)
                    self.assertEqual(Fraction(contrast(a, b), unit), direct_gap(left, right))

    def test_singleton(self):
        failures = {}
        counts, bins, margin = pairs(1, {}, failures)
        self.assertEqual((counts["shared"], counts["directional"]), (9, 0))
        self.assertEqual(bins, [dict(n=1, gap=0, pairs=9)])
        self.assertIsNone(margin)
        self.assertFalse(failures)

    def test_opposite_bits_still_allow_uniform(self):
        _, vectors = laws(3)
        a, b = (column(bits, vectors) for bits in ("1??", "0??"))
        self.assertEqual(a.possible & b.possible, {vectors[0]})
        self.assertTrue(compatible(a, b))
        self.assertEqual(contrast(a, b), 0)

    def test_sharp_construction_by_direct_comparisons(self):
        for n in range(2, 8):
            left = list(direct("10" + "?" * (n - 2)))
            right = list(direct("0" + "?" * (n - 1)))
            self.assertTrue(set(left).isdisjoint(right))
            self.assertEqual(direct_gap(left, right), Fraction(1, n * (n - 1)))

    def test_quota_boundaries(self):
        failures = {}
        for n in range(2, 8):
            rows = list(quotas(n, failures))
            self.assertEqual([row["k"] for row in rows], list(range(n + 1)))
            self.assertEqual([row["both_signs"] for row in rows], [0] + [n] * (n - 1) + [0])
            self.assertEqual([row["shared"] for row in rows], [1] + [0] * (n - 1) + [1])
            self.assertEqual(sum(r["subsets"] for r in rows), 2**n)
        self.assertFalse(failures)

    def test_first_failure_survives(self):
        failures = {}
        pairs(2, {2: {}}, failures)
        self.assertIn("M6l", failures["L965"])
        first = failures.copy()
        require(failures, "L965", False, "later failure")
        self.assertEqual(first, failures)

    def test_guard_coverage(self):
        entries = [f"* L{i}. Text" for i in range(962, 968)]
        verdicts = [dict(claim=f"L{i}", status="reproduced") for i in range(965, 968)]
        claims = ("  - id: L962\n    statement: >\n      Text\n    source:\n"
                  "    status: proved-in-lean\n")
        with self.assertRaisesRegex(ValueError, "missing axiom guard probability"):
            check_map(verdicts, "\n".join(entries), claims, "")
        with self.assertRaisesRegex(ValueError, "finite verdict coverage"):
            check_map(verdicts[:-1], "\n".join(entries), claims, "")

    def test_incomplete_report(self):
        with self.assertRaisesRegex(ValueError, "pairs.csv"):
            check_report({"pairs.csv": [dict(n=1), dict(n=2)]}, "\n| 1 |\n")

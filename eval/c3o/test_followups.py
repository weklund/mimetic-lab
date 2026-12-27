"""Artificial clocks, exact agreement, censoring and changes by position."""

import unittest

import numpy as np

from .convergence import TICKS, meetings
from .followups import WINDOWS, differences, increments, summarize
from .model import N


class Meetings(unittest.TestCase):
    def test_matches_at_cut_next_tick_last_tick_and_after_horizon(self):
        x = np.zeros((158, 5), dtype="i1")
        y = x.copy()
        y[0, 1] = 1  # Only the outgoing tick 42 differs.
        y[11, 2] = -1  # Tick 47 expires at tick 53.
        y[1:146:2, 3] = 1  # Through 114, expires at 120.
        y[:148:2, 4] = -1  # Through 115, still different at 120.
        hist = meetings(x, y)
        self.assertEqual(hist.sum(), 5)
        self.assertEqual(hist[[0, 1, 6, 73, 74]].tolist(), [1]*5)

    def test_equal_totals_do_not_mean_same_roster(self):
        x = np.zeros((158, 1), dtype="i1")
        y = x.copy()
        x[6:8, 0] = [1, -1]
        y[6:8, 0] = [-1, 1]
        self.assertEqual(meetings(x, y)[51-47], 1)

    def test_hidden_pair_can_matter_one_step_later(self):
        x = np.zeros((158, 1), dtype="i1")
        y = x.copy()
        y[[6, 14]] = 1  # Mismatches at 45 and 49.
        self.assertEqual(meetings(x, y)[55-47], 1)
        y[26] = 1  # Cannot diverge at 55 after five identical pairs.
        with self.assertRaisesRegex(ValueError, "Diverged"):
            meetings(x, y)

    def test_first_match_matches_direct_named_comparison(self):
        y = np.zeros((158, 80), dtype="i1")
        for i in range(80):
            y[1:2*i:2, i] = 1
        x = np.zeros_like(y)
        same = [np.all(x[j:j+12] == y[j:j+12], axis=0) for j in range(0, 148, 2)]
        first = np.argmax(same+[np.ones(80, dtype=bool)], axis=0)
        np.testing.assert_array_equal(meetings(x, y), np.bincount(first))

    def test_conditional_median_includes_censored(self):
        hist = [0]*(len(TICKS)+1)
        hist[0], hist[3], hist[-1] = N-10, 4, 6
        info, remaining = summarize(hist)
        self.assertEqual(remaining[:4], [10, 10, 10, 6])
        self.assertIsNone(info["median_tick_given_different"])
        self.assertEqual(info["distinct_given_different"], .6)
        hist[3], hist[-1] = 5, 5
        self.assertEqual(summarize(hist)[0]["median_tick_given_different"], 50)

    def test_empty_subset_and_bad_total(self):
        hist = [N]+[0]*len(TICKS)
        info, _ = summarize(hist)
        self.assertIsNone(info["distinct_given_different"])
        self.assertIsNone(info["median_tick_given_different"])
        with self.assertRaises(ValueError):
            summarize(hist[:-1])


class Profiles(unittest.TestCase):
    def test_window_endpoints_and_sign(self):
        x = [0]*73
        for t in (52, 53, 64, 65, 80, 81, 92, 93, 108, 109, 120):
            x[t-48] = N
        means, _ = differences([0]*73, x)
        self.assertEqual(means, dict.fromkeys(WINDOWS, -1/12))
        with self.assertRaises(ValueError):
            differences(x[:-1], x[:-1])

    def test_changes_keep_negative_values_and_empty_groups(self):
        seq = [dict.fromkeys(WINDOWS, v) for v in (.25, .5, .25, .25, .125, 0)]
        rows = increments(seq, [N//2, N, 0, N, N])
        self.assertEqual(rows[0]["late_drop_given_change"], -.5)
        self.assertIsNone(rows[2]["late_drop_given_change"])
        self.assertEqual([x["tick_cast"] for x in rows], [47, 46, 45, 44, 43])
        self.assertEqual(sum(x["late_drop"] for x in rows), .25)
        with self.assertRaisesRegex(ValueError, "changed pair"):
            increments(seq, [0]*5)


if __name__ == "__main__":
    unittest.main()

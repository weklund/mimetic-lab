"""Recurrence decompositions, missing outcomes and interruption boundaries."""

import unittest

import numpy as np

from .episodes import classify
from .followups import collect, partition, split


class Followups(unittest.TestCase):
    def test_breaks_and_boundaries(self):
        # Ignore pre-hit division and any break after 109 in a continuing run.
        roster = np.zeros((240, 7), dtype=int)
        roster[46:109, :4] = -12
        roster[47, 1] = 0
        roster[107, 2] = 12
        roster[108, 3] = 0
        roster[119, 3] = -12
        roster[35:109, 4] = 12
        roster[35, 5], roster[108, 5] = 12, -12
        joint, runs = classify(roster)
        self.assertEqual(joint.tolist(), [[4, 0, 0], [1, 1, 0], [0, 0, 1]])
        self.assertEqual(runs.tolist(), [1, 1])

    def test_zero_conditioning_set(self):
        row = partition([[0, 0, 0], [2, 1, 2], [1, 0, 0]], 0, 0, 6)
        self.assertIsNone(row["late_given_early"])
        self.assertIsNone(split(row, row)["establishment_term"])
        with self.assertRaises(ValueError):
            partition([[0, 0, 0], [2, 1, 2], [1, 0, 0]], 0, 1, 6)

    def test_symmetric_identity(self):
        p = partition([[4, 3, 1], [0, 0, 0], [0, 0, 2]], 0, 1, 10)
        l = partition([[3, 0, 1], [0, 0, 0], [0, 0, 6]], 0, 0, 10)
        self.assertEqual(p["renewed"], 3)
        for key, value in {"change": .1, "establishment_term": .25, "conditional_term": -.15}.items():
            self.assertAlmostEqual(split(p, l)[key], value)
            self.assertAlmostEqual(split(l, p)[key], -value)

    def test_all_partitions(self):
        rows, delta = collect()
        self.assertEqual((len(rows), len(delta)), (120, 60))
        for v in rows.values():
            self.assertEqual(v["same"]+v["other"]+v["neither"], v["early"])
            self.assertEqual(v["renewed"]+v["continuous"], v["same"])
            if v["early"]:
                self.assertAlmostEqual(v["late_given_early"]+v["switch"]+v["missing"], 1.)

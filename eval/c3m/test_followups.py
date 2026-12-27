"""Checks for the exploratory partitions, independent of claim scoring."""

from collections import defaultdict
import json
import unittest

import numpy as np

from .followups import contrasts, current, histories
from .model import FIELDS, HERE, N, ROUTES, RULES


class FollowupTests(unittest.TestCase):
    def test_current_includes_both_endpoints_only(self):
        curve = {tick: (0, 0) for tick in range(1, 121)}
        for field, first, last in (("P", 36, 47), ("L", 109, 120)):
            with self.subTest(field=field):
                sample = curve | {first: (2, 0), last: (0, 1),
                                  first-1: (0, 2), last+1: (2, 0)}
                self.assertEqual(current(sample, field, {field: 21}, n=2),
                                 dict(original=2, alternative=1, divided=21))
                with self.assertRaisesRegex(ValueError, "Division"):
                    current(sample, field, {field: 20}, n=2)
                sample[first] = (2, 1)
                with self.assertRaisesRegex(ValueError, "roster"):
                    current(sample, field, {field: 21}, n=2)

    def test_both_targets_count_once(self):
        records = np.zeros((7, len(FIELDS)), dtype="u1")
        records[:, FIELDS.index("O")] = [1, 1, 0, 1, 1, 1, 0]
        records[:, FIELDS.index("M")] = [0, 0, 1, 1, 1, 1, 0]
        self.assertEqual(histories(records, {"O": 5, "M": 4}),
                         dict(original_only=2, alternative_only=1, both=3, neither=1))
        with self.assertRaisesRegex(ValueError, "Hit counts"):
            histories(records, {"O": 5, "M": 1})
        records[0, FIELDS.index("O")] = 2
        with self.assertRaisesRegex(ValueError, "Nonbinary"):
            histories(records, {"O": 5, "M": 4})

    def test_all_contrasts_recover_registered_estimates(self):
        groups = defaultdict(dict)
        for row in contrasts():
            key = (row["rule"], row["route"], row["start"], row["treatment"], row["control"])
            self.assertEqual(row["denominator"], N if row["control"] == "K" else 12*N)
            self.assertEqual(row["difference_pp"], 100*row["difference_count"]/row["denominator"])
            self.assertNotIn(row["outcome"], groups[key])
            groups[key][row["outcome"]] = row["difference_count"]
        self.assertEqual(len(groups), len(RULES)*len(ROUTES)*6)
        for rule in RULES:
            effects = json.loads((HERE/f"{rule}.json").read_text())["effects"]
            registered = {(e["route"], e["field"], e["treatment"], e["control"]):
                          e["estimate"] for e in effects}
            for (family, route, start, arm, control), changes in groups.items():
                if family != rule:
                    continue
                self.assertEqual(sum(changes.values()), 0)
                if control == "K":
                    # Withdraw was scored K minus blanks. Switch used blanks minus K.
                    self.assertEqual(-(changes["original_only"]+changes["both"])/N,
                                     registered[route, "O", control, arm])
                    self.assertEqual((changes["alternative_only"]+changes["both"])/N,
                                     registered[route, "M", arm, control])
                else:
                    field = {36: "P", 109: "L"}[start]
                    self.assertEqual(changes["divided"]/(12*N),
                                     registered[route, field, arm, control])


if __name__ == "__main__":
    unittest.main()

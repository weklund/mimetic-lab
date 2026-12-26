"""Only interval endpoints may differ by platform rounding."""

import json
import unittest

from .__main__ import ROOT, verify_result


class ReplayTests(unittest.TestCase):
    def test_interval_roundoff_only(self):
        original = (ROOT / "results.json").read_text()
        data = json.loads(original)
        cell = data["L101"]["components"]["S-T"]
        cell["interval"][0] += 1e-14
        verify_result("results.json", original, json.dumps(data))
        for field, replacement in (("estimate", cell["estimate"] + 1e-14),
                                   ("status", "stated"), ("allowed", [-4, 4]),
                                   ("interval", None), ("interval", [0, 1])):
            with self.subTest(field=field), self.assertRaises(ValueError):
                old = cell[field]
                cell[field] = replacement
                verify_result("results.json", original, json.dumps(data))
            cell[field] = old

    def test_matrix_must_match_exactly(self):
        with self.assertRaises(ValueError):
            verify_result("confusion.csv", "0.4", "0.40000000000001")

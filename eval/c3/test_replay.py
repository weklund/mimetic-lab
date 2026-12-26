"""Only interval endpoints may differ by platform rounding."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from .__main__ import ROOT, verify_result
from .generate import check_destination, write


class DestinationTests(unittest.TestCase):
    def test_key_must_leave_checkout_even_via_symlink(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)
            output = path / "data"
            output.mkdir()
            (path / "inside").symlink_to(ROOT.parents[1], target_is_directory=True)
            for target in (ROOT.parents[1] / "answer", ROOT.parent / "answer",
                           path / "inside" / "answer", output / "answer"):
                with self.assertRaisesRegex(ValueError, "outside the checkout"):
                    check_destination(output, target)
            check_destination(output, path / "answer")

    def test_existing_output_stops_before_seed_or_key_creation(self):
        with TemporaryDirectory() as temp, patch("eval.c3.generate.randbits") as draw:
            path = Path(temp)
            private = path / "answer"
            for name in ("commitment.txt", "calibration.txt", "observations.txt.gz",
                         "fit.json", "predictions.txt", "key.json", "confusion.csv", "results.json"):
                directory = path / name
                directory.mkdir()
                existing = directory / name
                existing.write_bytes(b"keep")
                with self.assertRaises(FileExistsError):
                    write(directory, private)
                self.assertEqual(existing.read_bytes(), b"keep")
                self.assertFalse(private.exists())
            draw.assert_not_called()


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

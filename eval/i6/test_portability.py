"""Reject silent drift, including changes that leave a verdict intact."""

import json
import unittest

from .portability import compare


def bundle(n=12, result="stated", value="0.1"):
    return {"counts.json": json.dumps(dict(trials=16, designs=[[1]], outputs=[
                dict(seed=[1, 2], analyst="shared", within=n)])),
            "verdicts.csv": f"claim,value,status\nL750,{value},{result}\n",
            "recovery.csv": f"within\n{n/16}\n", "exact.json": "{}"}


class TestReplay(unittest.TestCase):
    def test_fingerprint(self):
        mac = bundle()
        linux = bundle(13, value="0.2")
        diff = json.loads(compare(mac, linux))
        self.assertEqual(diff["linux_outputs"][0]["within"], 13)
        self.assertEqual(diff["changed_estimates"][0]["macos_arm64"], "0.1")
        self.assertEqual(diff["changed_estimates"][0]["linux_x86_64"], "0.2")
        for key in ("recovery.csv", "verdicts.csv", "counts.json"):
            changed = {**linux, key: linux[key]+"\n"}
            self.assertNotEqual(compare(mac, linux), compare(mac, changed))

    def test_invariants(self):
        mac = bundle()
        for bad in (bundle(result="refuted"), {**mac, "exact.json": "[]"},
                    {**mac, "counts.json": mac["counts.json"].replace("shared", "independent")}):
            with self.assertRaises(ValueError):
                compare(mac, bad)

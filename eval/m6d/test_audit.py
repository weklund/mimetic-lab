"""Post-run regression for the independent audit. No registered data needed."""

import unittest

import numpy as np

from . import audit, sample


class AuditFixtures(unittest.TestCase):
    def test_tied_initial_votes_with_different_followups(self):
        # In A both arms have 120 initial T votes. The shown votes occupy two
        # history bins. Summing 0.1 and 0.2 before comparing with 0.3 can lose a tie.
        h = np.zeros((2, 8, 27), dtype=np.int64)
        h[:, :, -1] = 400
        for cell, counts in {0: (120, 0), 1: (40, 80), 4: (60, 0), 5: (80, 0)}.items():
            h[:, cell, 0], h[:, cell, 2] = counts
            h[:, cell, -1] -= sum(counts)
        h[1, 1, 0] += 1
        h[1, 1, -1] -= 1
        registered = sample.score(h, 10, 400)
        self.assertEqual(registered["weak"].tolist(), [True, False])
        calls = audit.independently_score(h, 10, 400)
        self.assertEqual(calls["weak"], 1)
        self.assertEqual(calls, {k: int(v.sum()) for k, v in registered.items()})

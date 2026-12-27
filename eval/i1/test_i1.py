"""Small witnesses with hand-computable probabilities and label checks."""

import unittest
from fractions import Fraction as Q
from itertools import product
from math import prod

from .exact import disclosure, integrated, law, pair_recurrence, separation, shuffle, three, weights


class IdentificationTests(unittest.TestCase):
    def test_no_self_future_or_negative_masks(self):
        for invalid in ((1,), (0, 2), (0, 4), (0, -1)):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                weights(invalid)

    def test_path_bits_are_chronological(self):
        # 3 sees only 1. A match with 2 alone gets no extra ticket.
        p = law((0, 0, 1))
        self.assertEqual(p[0b101], Q(1, 6))
        self.assertEqual(p[0b110], Q(1, 12))

    def test_independent_ticket_sampling(self):
        # Enumerate ticket indices explicitly. Here -1 and -2 denote target tickets.
        visible = [(), (0,), (0,), (1, 2), (0, 2, 3)]
        pools = [(-1, -2, *s) for s in visible]
        observed = [0] * (2**len(pools))
        for choices in product(*pools):
            votes = []
            for source in choices:
                votes.append(int(source == -1) if source < 0 else votes[source])
            observed[sum(v << j for j, v in enumerate(votes))] += 1
        masks = tuple(sum(1 << i for i in s) for s in visible)
        self.assertEqual(weights(masks), (observed, prod(map(len, pools))))

    def test_ordered_mass_and_tally_differ(self):
        self.assertEqual(integrated(4, 2), Q(1, 30))
        self.assertEqual(6*integrated(4, 2), Q(1, 5))

    def test_no_partially_filled_row_needed(self):
        # Voter 2 sees nobody and 3 sees both. Every row is empty or full.
        self.assertEqual(pair_recurrence((0, 0, 3)), {
            (0, 1): Q(1, 2), (0, 2): Q(5, 8), (1, 2): Q(5, 8)})

    def test_chain(self):
        self.assertEqual(pair_recurrence((0, 1, 2)), {
            (0, 1): Q(2, 3), (0, 2): Q(5, 9), (1, 2): Q(2, 3)})
        row = three()["paths"]["010"]
        self.assertEqual(row, {"copy": Q(1, 18), "fixed": Q(1, 18),
                               "shuffled": Q(5, 54), "shared": Q(5, 54)})

    def test_shuffle_single_record(self):
        self.assertEqual(shuffle({1: Q(1)}, 3),
                         {x: Q(1, 3) if x in (1, 2, 4) else Q(0) for x in range(8)})

    def test_post_review_bounds(self):
        self.assertEqual(separation(), {
            "tv_lower_bound": Q(2, 27), "attained_tv": Q(2, 27),
            "ordered_accuracy": Q(29, 54), "tally_accuracy": Q(1, 2)})

    def test_second_alone_is_uninformative(self):
        arms = disclosure()
        self.assertEqual(arms["shown"], dict(agreement=Q(2, 3), second_positive=Q(1, 2)))
        self.assertEqual(arms["hidden"], dict(agreement=Q(1, 2), second_positive=Q(1, 2)))

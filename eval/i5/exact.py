"""Exact forced and selective output distributions for either generating rule."""

from fractions import Fraction as Q
from itertools import accumulate
from typing import NamedTuple

from eval.i4.exact import binomial, integer_weights

from .laws import require, table


class Calls(NamedTuple):
    force_primary: Q
    force_copier: Q
    call_primary: Q
    call_copier: Q
    unresolved: Q

    def among_calls(self, side):
        issued = self.call_primary + self.call_copier
        return self[3-side]/issued if issued else None


def balanced(rows):
    return (rows[0].force_primary + rows[1].force_copier)/2


def scores(n, failure, success):
    """Likelihood ratios at counts 0..n. Multiplicities cancel in decisions."""
    a, b = failure.numerator, failure.denominator
    c, d = success.numerator, success.denominator
    x, y = a**n, b**n
    yield x, y
    for _ in range(n):
        x, y = x//a*c, y//b*d
        yield x, y


def boundaries(n, m, ratios):
    """Split confirming-stratum counts for each conflicting-stratum count.

    The primary/copier likelihood ratio falls with matches on conflicting
    reports and rises with matches on confirming reports. Each of the three
    cutoffs can only advance as the first count increases. All tests use
    integer cross products, including at exactly 1/19, 1 and 19.
    """
    high = list(scores(n-m, *ratios[2:]))
    end = len(high)
    right = forced = left = 0
    for a, b in scores(m, *ratios[:2]):
        # The first 'right' values call the copier. Values from 'left' call
        # the primary. A forced tie, if any, sits at index 'forced'.
        scaled_a, scaled_b = 19*a, 19*b
        while right < end and scaled_a*high[right][0] <= b*high[right][1]:
            right += 1
        forced = max(forced, right)
        while forced < end and a*high[forced][0] < b*high[forced][1]:
            forced += 1
        tie = forced < end and a*high[forced][0] == b*high[forced][1]
        left = max(left, forced+tie)
        while left < end and a*high[left][0] < scaled_b*high[left][1]:
            left += 1
        yield right, forced, tie, left


def integrate(n, m, cuts, cells):
    """Integer mass given m conflicting reports, before choosing their positions."""
    a, b, c, d = cells
    prefix = list(accumulate(binomial(n-m, d, c), initial=0))
    copier = forced_twice = below_primary = 0
    for mass, (r, f, tie, l) in zip(binomial(m, b, a), cuts, strict=True):
        copier += mass*prefix[r]
        forced_twice += mass*(prefix[f]+prefix[f+tie])
        below_primary += mass*prefix[l]
    return forced_twice, copier, below_primary


def recover(pair, n, error, assumed):
    """n is measured coverage. All 512-n public-only factors cancel."""
    require(0 <= n <= 512, "coverage")
    a, b, arm = pair
    left, right = (table(r, arm, assumed) for r in (a, b))
    if left == right or n == 0:
        return (Calls(Q(1, 2), Q(1, 2), Q(0), Q(0), Q(1)),)*2
    ratios = [x/y for x, y in zip(left, right, strict=True)]
    require(ratios[0] > ratios[1] and ratios[2] < ratios[3], "likelihood order")

    generators = [integer_weights(table(r, arm, error)) for r in (a, b)]
    totals = [[0]*3 for _ in generators]
    for m, ways in enumerate(binomial(n, 1, 1)):
        cuts = list(boundaries(n, m, ratios))
        for row, (_, cells) in zip(totals, generators, strict=True):
            for i, value in enumerate(integrate(n, m, cuts, cells)):
                row[i] += ways*value

    out = []
    for (forced, copier, below), (den, _) in zip(totals, generators, strict=True):
        total = den**n
        require(0 <= copier <= below <= total and 0 <= forced <= 2*total, "rates")
        out.append(Calls(1-Q(forced, 2*total), Q(forced, 2*total),
                         1-Q(below, total), Q(copier, total), Q(below-copier, total)))
    return tuple(out)

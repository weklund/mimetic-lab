"""Likelihood comparisons with integer masses. Decisions never use rounded rates."""

from fractions import Fraction as Q
from itertools import product
from math import lcm
from typing import NamedTuple

from .laws import PRIMARY, agreement, law, require


def integer_weights(probabilities):
    den = lcm(*(p.denominator for p in probabilities))
    return den, [int(den*p) for p in probabilities]


def binomial(n, success, failure):
    """Unnormalized masses in ascending success count, including multiplicity."""
    require(success > 0 and failure > 0, "positive cell masses")
    value = failure**n
    yield value
    for k in range(1, n+1):
        value = value*(n-k+1)*success//(k*failure)
        yield value


def select(a, b, c):
    """Credit forced ties in sixths. Selective output 3 denotes abstention."""
    best = max(a, b, c)
    ties = (a == best)+(b == best)+(c == best)
    credit = 6//ties
    winner = 0 if a == best else 1 if b == best else 2
    call = winner if best >= 19*(a+b+c-best) else 3
    return (credit if a == best else 0, credit if b == best else 0,
            credit if c == best else 0, call)


class Calls(NamedTuple):
    forced: tuple
    selective: tuple

    def rates(self, truth):
        i = PRIMARY.index(truth)
        correct = self.selective[i]
        return self.forced[i], correct, 1-correct-self.selective[3]


def arm_probabilities(arm, weak):
    q = [agreement(rule, arm) for rule in PRIMARY]
    if weak:
        baseline = agreement("I", arm, False)
        q += [(p+baseline)/2 for p in q]
    return q


def classify(design, n, weak=False):
    """Cancel arms common to the candidates, even under a misspecified truth.

    In each retained arm all candidate and generator weights have a common
    denominator. Binomial multiplicities cancel in decisions but count in mass.
    """
    require(n % len(design) == 0, "equal allocations")
    m = n//len(design)
    size = 6 if weak else 3
    columns = []
    total = 1
    for arm in design:
        q = arm_probabilities(arm, weak)
        if len(set(q[:3])) == 1:
            continue
        den, nums = integer_weights(q)
        total *= den**m
        columns.append(list(zip(*(binomial(m, a, den-a) for a in nums), strict=True)))

    by_truth = [[0]*7 for _ in range(size)]
    for cells in product(*columns):
        weights = [1]*size
        for factors in cells:
            weights = [a*b for a, b in zip(weights, factors, strict=True)]
        x, y, z, label = select(*weights[:3])
        for row, mass in zip(by_truth, weights, strict=True):
            row[0] += x*mass
            row[1] += y*mass
            row[2] += z*mass
            row[3+label] += mass
    out = {}
    for i, row in enumerate(by_truth):
        require(sum(row[:3]) == 6*total and sum(row[3:]) == total, (design, n, i))
        key = ("half-" if i >= 3 else "")+PRIMARY[i % 3]
        out[key] = Calls(tuple(Q(v, 6*total) for v in row[:3]),
                         tuple(Q(v, total) for v in row[3:]))
    return out


def strata(rule, arm, view):
    """Extra sign disagrees/agrees with D, then Y disagrees/agrees with D."""
    cells = [[Q(0), Q(0)], [Q(0), Q(0)]]
    for (extra, d, y), p in law(rule, arm, view).items():
        cells[int(extra == d)][int(y == d)] += p
    return cells


def paired_weights(a, b, arm, view):
    left, right = strata(a, arm, view), strata(b, arm, view)
    # The extra sign precedes the ballot. Its marginal is common to both rules.
    require(list(map(sum, left)) == list(map(sum, right)), "common stratum sizes")
    den, weights = integer_weights([v for table in (left, right) for row in table for v in row])
    return den, weights[:4], weights[4:]


def winning_mass(n, left, right):
    """Sum the larger mass over the 2x2 count table in quadratic time.

    Given m discordant extra signs, the likelihood ratio falls with matches
    among those m and rises with matches among the remaining n-m. The dividing
    index in the second stratum therefore only moves forward.
    """
    if left[3] < right[3]:
        left, right = right, left
    require(left[3] > right[3] and left[1] < right[1], "opposite slopes")
    total = 0
    for m, multiplicity in enumerate(binomial(n, 1, 1)):
        high = list(zip(binomial(n-m, left[3], left[2]),
                        binomial(n-m, right[3], right[2]), strict=True))
        tail_left = (left[2]+left[3])**(n-m)
        prefix_right = j = subtotal = 0
        for x, y in zip(binomial(m, left[1], left[0]),
                        binomial(m, right[1], right[0]), strict=True):
            while j < len(high) and x*high[j][0] < y*high[j][1]:
                tail_left -= high[j][0]
                prefix_right += high[j][1]
                j += 1
            subtotal += x*tail_left + y*prefix_right
        total += multiplicity*subtotal
    return total


def pair_accuracy(a, b, arm, view, n):
    if view == "public":
        require(law(a, arm) == law(b, arm), "public alias")
        return Q(1, 2)
    den, left, right = paired_weights(a, b, arm, view)
    return Q(winning_mass(n, left, right), 2*den**n)

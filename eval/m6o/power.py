"""Exact one-sided binomial thresholds for independent decisions."""

from fractions import Fraction as F
from functools import cache
from math import comb


def tail(n, k, p):
    """Direct integer sum, used independently to verify the chosen threshold."""
    a, d = p.numerator, p.denominator
    if not 0 <= k <= n + 1 or not 0 <= a <= d:
        raise ValueError("invalid binomial parameters")
    if k > n:
        return F(0)
    if a == d:
        return F(1)
    term = comb(n, k) * a**k * (d - a)**(n - k)
    total = term
    for j in range(k + 1, n + 1):
        term = term * (n - j + 1) * a // (j * (d - a))
        total += term
    return F(total, d**n)


class Frontier:
    """Integer numerators of P(X >= k) and P(X = k-1), initially n=0, k=1."""

    def __init__(self, p):
        self.a, self.d = p.numerator, p.denominator
        self.scale, self.mass, self.upper = 1, 1, 0

    def advance(self, n, k):
        self.scale *= self.d
        self.upper = self.upper * self.d + self.mass * self.a
        # Both possible next boundary masses follow from the previous k-1 term.
        self.next_mass = self.mass * self.a * n // k
        self.mass = self.mass * (self.d - self.a) * n // (n - k + 1)

    def raise_cutoff(self):
        self.mass = self.next_mass
        self.upper -= self.mass


@cache
def budget(p0, p1, cap=2000):
    """Return the first feasible (n, k), or None if no size through the cap works."""
    if not 0 <= p0 < p1 <= 1 or cap < 1:
        raise ValueError("require ordered probabilities and positive search cap")
    null, alt = Frontier(p0), Frontier(p1)
    k = 1
    for n in range(1, cap + 1):
        null.advance(n, k)
        alt.advance(n, k)
        # Adding a Bernoulli can only raise the smallest valid k by zero or one.
        if 20 * null.upper > null.scale:
            null.raise_cutoff()
            alt.raise_cutoff()
            k += 1
        if not 20 * null.upper <= null.scale < 20 * (null.upper + null.mass):
            raise ArithmeticError("wrong size threshold")
        if 5 * alt.upper >= 4 * alt.scale:
            if (tail(n, k, p0) != F(null.upper, null.scale)
                    or tail(n, k, p1) != F(alt.upper, alt.scale)):
                raise ArithmeticError("tail recurrence disagrees with integer sum")
            return n, k
    return None

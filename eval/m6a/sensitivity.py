"""Post-run diagnostic for L788. No imports from the frozen estimator or generator."""

from fractions import Fraction

import numpy as np


def population_bounds(delta, loss):
    """Equal independent loss in every cell, adversarial completion at analysis."""
    observed = (1-loss)*delta
    return observed-2*loss, observed+2*loss


def replay_independent_loss():
    """Reconstruct the exact registered loss stream and test in raw count units.

    Use flat 32-seat blocks, no category encoding, no inference helpers. Each
    missing positive-weight seat contributes 0 and each negative one contributes
    -1. Compare a squared statistic against a tabulated t threshold with df=99.
    """
    rng = np.random.Generator(np.random.PCG64([106601, 11]))
    counts = 0
    overall = 0
    for _ in range(128):
        shape = (128, 100, 32)
        uniforms = rng.integers(0, 100, shape, dtype=np.uint8)
        lost = rng.integers(0, 100, shape, dtype=np.uint8) < 5
        arm = np.arange(32)//4 % 4
        target = uniforms < np.choose(arm, [35, 35, 35, 45])
        plus = (arm == 0) | (arm == 3)
        gain = (plus & target & ~lost).sum(axis=2)
        cost = (~plus & (target | lost)).sum(axis=2)
        x = gain-cost
        s = x.sum(axis=1)
        overall += int(s.sum())
        v = 100*(x*x).sum(axis=1) - s*s
        counts += int(((s > 0) & (v > 0) & (99*s*s > 1.9842169515**2*v)).sum())
    return counts, Fraction(overall, 16384*800)


def diagnostic(loss_row):
    calls, mean = replay_independent_loss()
    if calls != loss_row["events"]["positive"]:
        raise ValueError("independent loss replay disagrees")
    delta = Fraction(1, 10)
    expected = population_bounds(delta, Fraction(1, 20))
    threshold = delta/(2+delta)
    if expected != (Fraction(-1, 200), Fraction(39, 200)) or threshold != Fraction(1, 21):
        raise ValueError("population loss calculation disagrees")
    return calls, mean, threshold

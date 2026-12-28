"""Post-review L921 checks, separate from the five preregistered archives."""

from .exact import PAIR, WEIGHTS, bounds, direct, regroup, subsets, survival


def zero_weights():
    groups = frozenset("AB"), frozenset("AC")
    rows = []
    for weights in (WEIGHTS[0], (1, 0), (0, 0)):
        _, scores = direct(PAIR, groups, weights)
        _, cost = regroup(PAIR, groups, weights)
        lo, hi = bounds(scores.values())
        count = lower = upper = both = naive_errors = 0
        for family in subsets(scores):
            if not family:
                continue
            a, b = bounds([scores[s] for s in family])
            observed = a == lo, b == hi
            if survival(cost, family) != observed:
                raise ValueError(f"L921 failed for {weights} and {family}")
            naive = frozenset(cost) in family, frozenset() in family
            count += 1
            lower += observed[0]
            upper += observed[1]
            both += all(observed)
            naive_errors += observed != naive
        rows.append(dict(w1=weights[0], w2=weights[1], feasible=count, lower=lower,
                         upper=upper, both=both, naive_errors=naive_errors))
    return rows

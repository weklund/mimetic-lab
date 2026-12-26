"""Necessary feasibility check for a minimum difference between two means."""


def contrast_bounds(treatment, control, minimum):
    """Each mean is a convex combination. An outer bound can rule out a claim.

    Clearing this check alone never establishes attainability. Callers must
    supply all admissible conditional values with the limit in the same units.
    """
    a, b = tuple(treatment), tuple(control)
    if not a or not b:
        raise ValueError("empty support")
    lo, hi = min(a)-max(b), max(a)-min(b)
    return dict(lower=lo, upper=hi, minimum=minimum, excluded=hi < minimum)

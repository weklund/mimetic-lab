"""Fixed display schedules and the census of who sees each post."""

from collections import defaultdict

from eval.c3d.model import PEOPLE, STEPS

GRIDS = "PCM"
ARMS = ("EE", "EL", "LE", "LL")
# Grid -> (early and late first display, early repeats, repeat shift, overlap).
DESIGNS = {
    "P": ((1, 3), (5, 6, 9), 2, 1),
    "C": ((1, 3), (5, 6, 7), 2, 2),
    "M": ((1, 4), (6, 7, 9), 1, 1),
}


def lags(grid, arm):
    first, repeats, delay, _ = DESIGNS[grid]
    shift = delay if arm[1] == "L" else 0
    return (first[arm[0] == "L"], *(a + shift for a in repeats))


PANELS = {g + arm: lags(g, arm) for g in GRIDS for arm in ARMS}


def census(ages, overlap):
    """Return post dates for every panel. Post 0 is the newest opening slot."""
    if len(ages) != 4 or tuple(sorted(set(ages))) != ages or not 1 <= ages[0] < ages[-1] < PEOPLE:
        raise ValueError("Need four ordered distinct other voters")
    viewers = defaultdict(list)
    last = set()
    rows = []
    for t in range(1, STEPS+1):
        dates = tuple(t - lag for lag in ages)
        shared = len(last.intersection(dates)) if last else None
        if t > 1 and shared != overlap:
            raise ValueError("Wrong consecutive overlap")
        for post in dates:
            viewers[post].append(t)
        rows.append((t, *dates, sum(ages), shared))
        last = set(dates)
    # Each post has an eleven-update window before the author votes again.
    for post in range(1, STEPS - PEOPLE + 2):
        visits = viewers[post]
        if tuple(v - post for v in visits) != ages or len({v % PEOPLE for v in visits}) != 4:
            raise ValueError("Incomplete circulation")
    return rows


def check_schedules():
    if sum(PANELS["MEL"]) != sum(PANELS["MLE"]):
        raise ValueError("Unequal total advancement")
    return {p: census(ages, DESIGNS[p[0]][-1]) for p, ages in PANELS.items()}

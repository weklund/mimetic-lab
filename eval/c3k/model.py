"""Fresh paired C3j rosters with two complete 60-tick follow-up windows."""

from pathlib import Path

import numpy as np

from eval.c3i.model import N, OPENINGS, RULES, simulate
from eval.c3i.routes import LOCAL, MATCHED, TICKS
from eval.c3j.model import ENVIRONMENTS, check_mixture, evidence

HERE = Path(__file__).parent
ROUTES = (LOCAL, *MATCHED)
WINDOW = 60
HORIZON = TICKS+2*WINDOW


def uniform(opening, stream, n, width):
    seed = np.random.SeedSequence([86296, OPENINGS.index(opening), stream])
    return np.random.Generator(np.random.PCG64(seed)).random((n, width))


def inputs(opening, n=N):
    u = uniform(opening, 0, n, 2+2*HORIZON)
    a, b = np.where(u[:, :2] < .5, 1, -1).astype("i1").T
    correct = np.where(u[:, 2:] < 2/3, 1, -1).astype("i1")
    start = np.zeros((n, 12), dtype="i1")
    if opening == "primary":
        start[:, -1] = 1
    elif opening == "split":
        order = uniform(opening, 1, n, 12).argsort(axis=1, stable=True)
        start = np.array([1]*5 + [-1]*5 + [0]*2, dtype="i1")[order]
    else:
        start[:] = [1, -1]*6
    return start, a, b, dict(evidence(a, b, correct))


def draws(opening, rule, n=N):
    return uniform(opening, 2+RULES.index(rule), n, 2*HORIZON).T.copy()


def paths(rule, start, signals, u, route, same):
    # A complete roster suffices to resume C3i's kernel. Never restart the votes
    # or draws at an event. The two time blocks meet after twenty full cycles.
    tapes = {}
    for env, (_, private) in signals.items():
        mid = 2*TICKS
        left = simulate(rule, start, private[:mid], u[:mid], route)
        right = simulate(rule, left[:, -12:], private[mid:], u[mid:], route)
        tapes[env] = np.hstack((left, right[:, 12:]))
    check_mixture(tapes, same)
    return tapes


def first(mask, missing):
    return np.where(mask.any(axis=1), mask.argmax(axis=1)+1, missing)


def events(path):
    """Signed bytes H,C,D,A,B,R,target. Zero waits are inapplicable, 61 censored."""
    n = len(path)
    pairs = path.reshape(n, HORIZON+6, 2)
    sums = pairs.sum(axis=2).cumsum(axis=1, dtype=np.int16)
    roster = sums[:, 6:]-sums[:, :-6]
    unanimous = np.where(abs(roster) == 12, np.sign(roster), 0)
    out = np.zeros((n, 7), dtype="i1")
    h = first(unanimous[:, :TICKS] != 0, 0)
    i = np.flatnonzero(h)
    target = unanimous[i, h[i]-1]
    out[i, 0], out[i, 1] = h[i], target
    # Index h is the first tick after the hit in this zero-based matrix.
    offsets = np.arange(WINDOW)
    later = unanimous[i[:, None], h[i, None]+offsets]
    d = first(later != target[:, None], WINDOW+1)
    out[i, 2] = d
    j = i[d <= WINDOW]
    broken = h[j]+d[d <= WINDOW]
    out[j, 3:5] = pairs[j, broken+5]
    later = unanimous[j[:, None], broken[:, None]+offsets]
    wait = first(later != 0, WINDOW+1)
    out[j, 5] = wait
    seen = wait <= WINDOW
    out[j[seen], 6] = unanimous[j[seen], broken[seen]+wait[seen]-1]
    # Five other pairs must update. At lag five only an immediate joint
    # reversal at the break can have become unanimous on the opposite side.
    early = j[wait < 6]
    if (wait < 5).any() or np.any(out[early, 6] != -out[early, 1]) or np.any(
            out[early, 3:5] != out[early, 6, None]):
        raise ValueError("Impossible early return")
    return out


def summarize(record, a, b):
    h, target, d, left, right, wait, again = record.T
    entered = h > 0
    broke = (d > 0) & (d <= WINDOW)
    returned = again != 0
    same = returned & (again == target)
    solo = broke & ((left == target) ^ (right == target))
    reverse = solo & ((left == -target) | (right == -target))
    against = ((left != target) & (a != target)) | ((right != target) & (b != target))
    opposed = a != b
    masks = dict(entered=entered, survived=d > 6, broke=broke, returned=returned, same=same,
                 solo=solo & opposed, conflict=solo & opposed & against,
                 reversal=reverse & opposed, conflict_reversal=reverse & opposed & against)
    counts = {k: int(v.sum()) for k, v in masks.items()}
    for name, mask in [("abstain", solo & ~reverse), ("switch", reverse), ("joint", broke & ~solo)]:
        counts[name] = dict(breaks=int(mask.sum()), returns=int((mask & returned).sum()),
                            same=int((mask & same).sum()))
    # Relative votes at break (retain, abstain, reverse). Row is A, column B.
    relative = (1-left*target)*3+(1-right*target)
    counts["break_pairs"] = np.bincount(relative[broke], minlength=9).reshape(3, 3).tolist()

    def by(values):
        return np.bincount(values, minlength=WINDOW+2).cumsum()[:WINDOW+1]

    survival = counts["entered"]-by(d[entered])
    curve = np.column_stack((survival, by(wait[same]), by(wait[returned & ~same])))
    counts["restricted_total"] = int(survival[:-1].sum())
    counts["median"] = (int(np.argmax(2*survival <= counts["entered"]))
                        if counts["entered"] and 2*survival[-1] <= counts["entered"] else None)
    return counts, curve

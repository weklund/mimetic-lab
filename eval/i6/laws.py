"""Exact group probabilities and the registered channel checks."""

from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import comb
from typing import NamedTuple

from eval.i4.laws import PAIRS, law
from eval.i5.laws import OVERLAP, measured

H = (Q(0), Q(1, 20), Q(1, 10), OVERLAP, Q(1, 5))
E = (Q(1, 20), Q(7, 95), Q(1, 10), Q(1, 8), Q(3, 20),
     Q(1, 6), Q(1, 5), Q(1, 4), Q(3, 10))
REPEATS = (1, 2, 3, 5, 9)
TENTH = Q(1, 10)
FIFTH = Q(1, 5)
MATCHED = ((H[0], FIFTH), (H[1], Q(1, 6)), (H[2], Q(1, 8)), (H[3], Q(7, 95)))
# (groups measured, reports per measured group, audits among those groups)
BUDGET = ((512, 1, 0), (256, 2, 0), (128, 4, 0), (384, 1, 32),
          (256, 1, 64), (128, 0, 128))


class Design(NamedTuple):
    h: Q
    e: Q
    m: int = 512
    k: int = 1
    audits: int = 0

    def strata(self):
        return [(audit, n) for audit, n in ((True, self.audits),
                (False, self.m-self.audits)) if n]


def designs():
    rates = [(H[0], e) for e in (E[0], TENTH, FIFTH)]
    rates.extend((h, TENTH) for h in H)
    rates.extend(MATCHED)
    rows = [Design(h, e, k=k) for h, e in rates for k in REPEATS]
    rows.extend(Design(h, TENTH, *plan) for h in H for plan in BUDGET)
    return tuple(dict.fromkeys(rows))


def check(test, detail):
    if not test:
        raise ValueError(f"I6 verification failed at {detail}")


def marginal(h, e):
    return h + (1-2*h)*e


def correlation(h, e):
    u = marginal(h, e)
    return h*(1-h)*(1-2*e)**2/(u*(1-u)) if 0 < u < 1 else None


@cache
def cue_cells(rule, arm):
    """Collapse the two display signs. Indices are X=D and Y=D."""
    cells = [[Q(0), Q(0)], [Q(0), Q(0)]]
    for (x, d, y), p in law(rule, arm, "cue").items():
        cells[int(x == d)][int(y == d)] += p
    return cells


@cache
def count_law(k, h, e):
    """P(j confirming reports | X=D). The shared flip is drawn only once."""
    base = tuple(comb(k, j)*(1-e)**j*e**(k-j) for j in range(k+1))
    return tuple((1-h)*a+h*b for a, b in zip(base, reversed(base), strict=True))


@cache
def cells(rule, arm, k, audited, h, e):
    """Order: audit bit X=D (if read), j confirming reports, Y=D."""
    cue = cue_cells(rule, arm)
    counts = count_law(k, h, e)
    rows = []
    for selection in (((0,), (1,)) if audited else ((0, 1),)):
        for j in range(k+1):
            for y in (0, 1):
                rows.append(sum(cue[x][y]*counts[j if x else k-j] for x in selection))
    check(sum(rows) == 1 and min(rows) >= 0, (rule, k, h, e))
    return tuple(rows)


def ordered(rule, arm, k, h, e, audit=False):
    """Direct enumeration, retaining D and every ordered report separately."""
    result = {}
    for (x, d, y), p in law(rule, arm, "cue").items():
        for r in (0, 1):
            base = p*(1-h if r == x else h)
            for z in product((0, 1), repeat=k):
                key = ((x,) if audit else ()) + z + (d, y)
                w = base
                for bit in z:
                    w *= (1-e if bit == r else e)
                result[key] = result.get(key, Q(0)) + w
    check(sum(result.values()) == 1 and min(result.values()) >= 0, "ordered")
    return result


def collapse(masses, k, audit):
    result = [Q(0)]*((4 if audit else 2)*(k+1))
    for key, p in masses.items():
        d, y = key[-2:]
        i = int(audit and key[0] == d)*(k+1) + key[int(audit):-2].count(d)
        result[2*i+(y == d)] += p
    return tuple(result)


def algebra():
    """L733. Fail closed on broken identities, preserving exact fractions."""
    witnesses = []
    for e in (Q(0), TENTH, FIFTH, Q(1, 2)):
        for k in range(7):
            p = ordered("S", "C", k, OVERLAP, e)
            q = ordered("GS", "C", k, Q(0), e)
            a = ordered("S", "C", k, OVERLAP, e, True)
            b = ordered("GS", "C", k, Q(0), e, True)
            check(p == q and a != b, ("overlap", e, k))
            for rule, h, plain, audited in (("S", OVERLAP, p, a), ("GS", Q(0), q, b)):
                for audit, records in enumerate((plain, audited)):
                    check(collapse(records, k, audit) == cells(rule, "C", k, audit, h, e),
                          ("collapse", rule, k, audit, e))
            tv = sum(abs(a[key]-b[key]) for key in a)/2
            witnesses.append(dict(k=k, e=str(e), cells=len(p), identical=p == q,
                                  audited_tv=str(tv), rho_S=str(correlation(OVERLAP, e)),
                                  rho_GS=str(correlation(Q(0), e))))
    checks = []
    for left, right, arm in PAIRS:
        for rule, h, e in product((left, right), H, E):
            u = marginal(h, e)
            pair = ordered(rule, arm, 2, h, e, True)
            disagree = one = both = Q(0)
            for (x, z, w, _, _), p in pair.items():
                disagree += p*(z != w)
                one += p*(z != x)
                both += p*(z != x and w != x)
            check(one == u and disagree == 2*e*(1-e)
                  and both-u*u == h*(1-h)*(1-2*e)**2, ("moments", rule, h, e))
            check(ordered(rule, arm, 1, h, e) == measured(rule, arm, u),
                  ("I5", rule, h, e))
            check(collapse(pair, 2, True) == cells(rule, arm, 2, True, h, e),
                  ("pair", rule, h, e))
            checks.append(dict(rule=rule, arm=arm, h=str(h), e=str(e), u=str(u),
                               disagreement=str(disagree), covariance=str(both-u*u)))
    return dict(witnesses=witnesses, identities=checks)

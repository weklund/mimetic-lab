"""I7. Exact masses before and after collapsing the two signs of the display."""

from fractions import Fraction as Q
from functools import cache
from itertools import product
from typing import NamedTuple

from eval.i4.laws import PAIRS, law

T, SHARE = Q(59, 270), Q(5888, 12449)
LOW, HIGH = Q(1, 10), Q(1, 5)
H = (Q(1, 20), LOW, HIGH, T, Q(3, 10))
R = (Q(0), Q(1, 4), SHARE, Q(3, 4), Q(1))
RATES = ((HIGH, LOW), (T, T), (LOW, LOW))
BUDGETS = ((256, 64), (1024, 256))
LINKED = (0, 32, 128, 512, 1024, 2048)
FULL = (128, 256, 512, 1024, 2048, 4096)
VIEWS = ("ZA", "Z", "A")


def check(condition, detail):
    if not condition:
        raise ValueError(f"I7 verification failed at {detail}")


class Design(NamedTuple):
    z: int
    a: int
    p: int
    u: Q
    v: Q
    r: Q = Q(0)

    def strata(self):
        numbers = self.p, self.z-self.p, self.a-self.p
        check(min(numbers) >= 0 and 0 < sum(numbers) <= 4096, self)
        return [(view, n) for view, n in zip(VIEWS, numbers, strict=True) if n]


def designs():
    plans = [Design(z, a, p, u, v) for z, a in BUDGETS
             for p in (0, a//4, a//2, a) for u, v in RATES]
    for v in (LOW, HIGH):
        plans.extend(Design(2048, a, a, HIGH, v) for a in LINKED)
        plans.extend(Design(n, n, n, HIGH, v) for n in FULL)
    plans.extend(Design(2048, 2048, 2048, u, v, r) for u, v in RATES for r in R)
    return tuple(dict.fromkeys(plans))


@cache
def full(rule, arm, u, v, r):
    """P(Z,A,D,Y). The four conditional cells are indexed by the two errors."""
    both = (1-r)*u*v + r*min(u, v)
    errors = (1-u-v+both, v-both, u-both, both)
    out = {}
    for (x, d, y), p in law(rule, arm, "cue").items():
        for z, a in product((0, 1), repeat=2):
            key = z, a, d, y
            out[key] = out.get(key, Q(0)) + p*errors[2*(x != z)+(x != a)]
    check(sum(out.values()) == 1 and min(out.values()) >= 0, (rule, u, v, r))
    return out


def single(mass, i):
    out = {}
    for record, prob in mass.items():
        key = record[i], *record[2:]
        out[key] = out.get(key, Q(0))+prob
    return out


@cache
def cells(rule, arm, view, u, v, r):
    """Measured bits agreeing with D (Z before A), then Y agreeing with D."""
    check(view in VIEWS, view)
    result = [Q(0)] * (2**(len(view)+1))
    for (z, a, d, y), prob in full(rule, arm, u, v, r).items():
        j = 0
        for bit in view:
            j = 2*j+((z if bit == "Z" else a) == d)
        result[2*j+(y == d)] += prob
    return tuple(result)


def exact():
    rows = []
    for primary, copier, arm in PAIRS:
        for rule, u, v, r in product((primary, copier), H, H, R):
            mass = full(rule, arm, u, v, r)
            for i, rate in enumerate((u, v)):
                expected = {}
                for (x, d, y), prob in law(rule, arm, "cue").items():
                    for b in (0, 1):
                        key = b, d, y
                        expected[key] = expected.get(key, Q(0)) + prob*(1-rate if x == b else rate)
                check(single(mass, i) == expected, ("margin", rule, i, rate))
            if arm == "C" and not r:
                c = Q(27 if rule == "S" else 19, 105)
                moments = [sum(p if k[i] == k[j] else -p for k, p in mass.items())
                           for i, j in ((3, 0), (3, 1), (0, 1))]
                check(moments == [c*(1-2*u), c*(1-2*v), (1-2*u)*(1-2*v)], "moments")
            if r == 1 and u == v:
                check(all(z == a or not p for (z, a, _, _), p in mass.items()), "duplicate")
            rows.append(dict(arm=arm, rule=rule, u=str(u), v=str(v), r=str(r),
                             za=list(map(str, cells(rule, arm, "ZA", u, v, r)))))
    s = full("S", "C", T, T, 0)
    gs = full("GS", "C", LOW, LOW, 0)
    check(all(single(s, i) == single(gs, i) for i in (0, 1)), "unlinked")
    check(s != gs and full("S", "C", T, T, SHARE) == gs, "paired witness")
    return dict(grid=rows, witness=[dict(bits=list(k), independent=str(s[k]), shared=str(gs[k]))
                                   for k in sorted(gs)])

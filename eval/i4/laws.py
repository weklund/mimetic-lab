"""Rational one-group laws. Order of each complete record is T, X, D, Y."""

from fractions import Fraction as Q
from functools import cache
from itertools import combinations, product

ARMS = "ABCD"
PRIMARY = ("I", "L", "S")
RULES = (*PRIMARY, "GL", "GS")
PAIRS = (("L", "GL", "B"), ("S", "GS", "C"))
VIEWS = {"public": (2, 3), "state": (0, 2, 3), "cue": (1, 2, 3)}
DESIGNS = ("A", "AB", "AC", "AD", "BC", "ABCD")
BUDGETS = (16, 32, 64, 128, 256, 512)


def require(ok, detail):
    if not ok:
        raise ValueError(f"I4 verification failed at {detail}")


def signal(observed, state, accuracy):
    return accuracy if state == observed else 1-accuracy


def choice(rule, arm, visible, x, d, y):
    """Probability of ballot y, with no true state available to the participant."""
    fallback = signal(y, x, Q(2, 3))
    if not visible:
        return fallback
    reliable, paid = arm in "AB", arm in "AC"
    if rule in ("I", "GL", "GS"):
        copy = {"I": Q(8, 17), "GL": Q(8, 17) if reliable else Q(0),
                "GS": (Q(8, 17) if reliable else Q(16, 35)) if paid else Q(0)}
        return copy[rule]*(y == d)+(1-copy[rule])*fallback
    if rule == "L":
        # The fair prior cancels. Conditional independence gives a product.
        r = Q(3, 4) if reliable else Q(1, 2)
        weights = [signal(x, t, Q(2, 3))*signal(d, t, r) for t in (0, 1)]
    elif rule == "S":
        # Exponentiate the two additive utility terms.
        weights = [Q(2**(x == a)*3**(paid and d == a)) for a in (0, 1)]
    else:
        raise ValueError(rule)
    return weights[y]/sum(weights)


@cache
def joint(rule, arm, visible=True):
    require(rule in RULES and arm in tuple(ARMS), (rule, arm))
    r = Q(3, 4) if arm in "AB" else Q(1, 2)
    result = {}
    for t, x, d, y in product((0, 1), repeat=4):
        mass = signal(x, t, Q(2, 3))*signal(d, t, r)/2
        result[t, x, d, y] = mass*choice(rule, arm, visible, x, d, y)
    require(sum(result.values()) == 1 and min(result.values()) > 0, "normalization")
    for record, p in result.items():
        require(p == result[tuple(1-i for i in record)], ("symmetry", record))
    return result


@cache
def law(rule, arm, view="public", visible=True):
    result = {}
    for record, p in joint(rule, arm, visible).items():
        observed = tuple(record[i] for i in VIEWS[view])
        result[observed] = result.get(observed, Q(0))+p
    return result


def distance(left, right):
    require(left.keys() == right.keys(), "observation support")
    return sum(abs(p-right[k]) for k, p in left.items())/2


def gap(a, b, arm, view="public", visible=True):
    return distance(law(a, arm, view, visible), law(b, arm, view, visible))


@cache
def agreement(rule, arm, visible=True):
    return sum(p for (d, y), p in law(rule, arm, "public", visible).items() if d == y)


def designs():
    for n in range(1, 5):
        for subset in combinations(ARMS, n):
            yield "".join(subset)


def aliases(design):
    return [(a, b) for a, b in combinations(RULES, 2)
            if all(law(a, arm) == law(b, arm) for arm in design)]


def primary_aliases(design):
    return [(a, b) for a, b in aliases(design) if a in PRIMARY and b in PRIMARY]

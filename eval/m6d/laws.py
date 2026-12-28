"""Exact M6d histories. Keep the reinforcement draw shared by revision and action."""

from fractions import Fraction as Q
from functools import cache
from itertools import product

RULES = "NFLDMP"
ALL_RULES = RULES+"IS"
UPTAKES = (10, 5, 0)
VISIBILITY = ("public", "private")
REMINDERS = ("hold", "release")
RECORDS = ("neutral", "strong")
MENUS = ("limited", "open")
ARMS = ("hidden", "shown")
FACTORS = (ALL_RULES, UPTAKES, VISIBILITY, REMINDERS, RECORDS, MENUS)
FIELDS = ("rule", "private_pct", "visibility", "reminder", "record", "menu")
HISTORIES = tuple("".join(h) for h in product("TOB", repeat=3))
BASE = {"T": Q(7, 20), "O": Q(7, 20), "B": Q(3, 10)}
EXTRA = {"F": Q(2, 5), "M": Q(2, 5), "P": Q(1, 5), "I": Q(1, 2)*Q(4, 5)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def reinforce(rule, visibility, reminder):
    if rule in ("M", "I"):
        return Q(1)
    if rule in ("D", "S"):
        return Q(int(visibility == "public" and reminder == "hold"))
    if rule == "P":
        return Q(1, 2)**((visibility == "private")+(reminder == "release"))
    return Q()


def policy(rule, active):
    """Probability of retaining T when challenged and acting on a retained T."""
    keep, pay = Q(1, 5), Q(3, 20)
    if active and rule in ("I", "S"):
        return keep+(1-keep)*Q(3, 4), pay+(1-pay)*Q(7, 17)
    if active:
        return Q(4, 5), Q(1, 2)
    return keep, Q(1, 2) if rule == "L" else pay


def paths(rule, shift, visibility, reminder):
    """Yield initial choice, provisional choice, policy, active flag and mass."""
    for x, base in BASE.items():
        unchanged = base-(shift if x == "O" else 0)
        yield x, x, None, False, unchanged*Q(3, 5)
        # After a fresh draw even a moved observer uses ordinary rates.
        fresh = (unchanged+(shift if x == "T" else 0))*Q(2, 5)
        for name, p in BASE.items():
            yield x, name, None, False, fresh*p
    if shift:
        a = reinforce(rule, visibility, reminder)
        yield "T", "T", rule, True, shift*Q(3, 5)*a
        yield "T", "T", rule, False, shift*Q(3, 5)*(1-a)


def action(y, willingness, menu, extra):
    """Leave an eligible sanction unchanged. Spend only the no-action mass."""
    background = Q(1, 20) if menu == "open" else Q()
    t = willingness if y == "T" else background
    o = Q(3, 20) if y == "O" else background
    if menu == "open" and y != "T":
        t += extra
    require(0 <= t and 0 <= o and t+o <= 1, "invalid action distribution")
    return {"T": t, "O": o, "B": 1-t-o}


@cache
def law(rule, private, visibility, reminder, record, menu, arm, override=None):
    cell = (rule, private, visibility, reminder, record, menu, arm)
    require(all(v in tuple(grid) for v, grid in zip(cell, (*FACTORS, ARMS), strict=True)),
            f"unknown cell {cell}")
    if override is not None:
        require(rule in ("D", "M") and override in (0, Q(1, 5), Q(2, 5)), "invalid override")
    shift = Q(private if visibility == "private" else 10, 100)
    if arm == "hidden" or rule == "N":
        shift = Q()
    h = EXTRA.get(rule, Q()) if override is None else override
    mass = dict.fromkeys(HISTORIES, Q())
    for x, name, moved, active, weight in paths(rule, shift, visibility, reminder):
        if not weight:
            continue
        keep, willingness = policy(moved, active)
        revisions = {name: Q(1)}
        if name == "T" and record == "strong":
            revisions = {"T": keep, "O": (1-keep)/4, "B": (1-keep)*3/4}
        for y, p in revisions.items():
            for z, a in action(y, willingness, menu, h if moved else Q()).items():
                mass[x+y+z] += weight*p*a
    require(min(mass.values()) >= 0 and sum(mass.values()) == 1, "invalid history probabilities")
    return tuple(mass.values())


def margins(probs):
    m = dict(zip(HISTORIES, probs, strict=True))
    def total(check):
        return sum((p for h, p in m.items() if check(*h)), Q())
    return dict(x=total(lambda x, y, z: x == "T"), y=total(lambda x, y, z: y == "T"),
                z=total(lambda x, y, z: z == "T"), xy=total(lambda x, y, z: x == y == "T"),
                other=total(lambda x, y, z: z == "O"), any_action=1-total(lambda x, y, z: z == "B"),
                off=total(lambda x, y, z: z != "B" and z != y),
                withheld=total(lambda x, y, z: x == "T" and y == "B"),
                w=m["TBT"]-m["TBO"])


def difference(shown, hidden):
    return {k: shown[k]-hidden[k] for k in shown}

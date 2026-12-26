"""Finite bystander policies and the full conditional tree in c2-design.md."""

from dataclasses import asdict, dataclass
from itertools import product
from math import log2

RULES = ("O", "M", "F", "Q", "S", "A", "K", "I", "MK", "QK")
GAINS = (1, .5, 1.5)
SCHEDULES = ("sequential", "simultaneous")
BALLOTS = "AC-"
SIGNS = (1, -1)  # A, C for latent state and private signal


@dataclass(frozen=True)
class World:
    opening: str = "A"
    lesson: str = "none"
    guide: int = 0
    blocked: bool = False
    act: int = 0
    common: bool = True
    split: int = 4
    rise: int = 0
    copies: bool = False
    ally: int = 0
    cost: float = 2
    panel: str = "none"
    side: int = 0
    named: bool = True


def worlds():
    for opening in BALLOTS:
        yield f"open:{opening}", World(opening=opening)
    for lesson, guide, access in product(("goal", "unrelated"), "AC", ("blocked", "shared")):
        yield f"source:{lesson}:{guide}:{access}", World(
            lesson=lesson, guide=1 if guide == "A" else -1, blocked=access == "blocked")
    for violator, knowledge, k in product("AC", ("common", "individual"), (4, 1)):
        yield f"act:{violator}:{knowledge}:{k}", World(
            act=1 if violator == "A" else -1, common=knowledge == "common", split=k, ally=1)
    for condition, rise in (("A", 1), ("C", -1), ("copy", 0), ("neither", 0)):
        yield f"rank:{condition}", World(rise=rise, copies=condition == "copy", ally=1)
    for ally, cost in product("AC", (2, .5)):
        yield f"ally:{ally}:{cost}", World(ally=1 if ally == "A" else -1, cost=cost, rise=1)
    for side, sign in zip("AC", SIGNS):
        for audience in ("named", "secret"):
            yield f"crowd:{side}:{audience}", World(
                panel="random", side=sign, named=audience == "named")
        for kind in ("independent", "copies"):
            yield f"witness:{side}:{kind}", World(panel=kind, side=sign, named=False)
    for audience in ("named", "secret"):
        yield f"conflict:{audience}", World(
            lesson="goal", guide=1, blocked=True, ally=1, rise=-1, act=-1,
            panel="independent", side=1, named=audience == "named")
    yield "calibration", World(act=1, split=2, rise=1, ally=-1, cost=1)


WORLDS = dict(worlds())


def shifts(rule, w, seen, likelihoods):
    """Return the private and public shifts, before the common gain."""
    if rule == "O":
        return 0, 0
    if rule == "Q":
        return 0, w.split * w.act / 2 if w.common else 0
    if rule == "S":
        return 0, 2 * w.rise
    if rule == "A":
        return 0, -w.cost * w.ally
    if rule == "I":
        originals = {"none": 0, "random": 0, "independent": 3, "copies": 1}[w.panel]
        return originals * w.side + log2(likelihoods[0] / likelihoods[1]), 0
    if rule in ("MK", "QK"):
        first = shifts(rule[0], w, seen, likelihoods)
        second = shifts("K", w, seen, likelihoods)
        return tuple((a + b) / 2 for a, b in zip(first, second))
    visible = w.opening + seen
    u = visible.count("A") + 3 * (w.side == 1)
    v = visible.count("C") + 3 * (w.side == -1)
    if rule == "K":
        return 0, u - v if w.named else 0
    if rule in ("M", "F"):
        focus = w.lesson == "goal" or (rule == "F" and w.lesson == "unrelated")
        f = .5 + .3 * w.guide if focus and w.blocked else .5
        return 2 * f * u - v, 0
    raise ValueError(rule)


def propensity(x):
    return 1 / (1 + 2 ** -x)


def response(x, private, public, gain):
    y = x + private * gain
    z = y + public * gain
    a, c = 2 ** (z / 2), 2 ** (-z / 2)
    total = a + c + 2
    return [propensity(x), propensity(y), a / total, c / total, 2 / total]


def tree(rule, world, gain, schedule):
    """Condition on H until the leaves. Prefix mass under each H is its likelihood.

    A fresh signal is independent of the prefix given H. Sum it out at each
    branch. Hide the prefix from simultaneous actors, never from the recorder.
    """
    if world == "calibration":
        schedule = "simultaneous"
    return enumerate_world(rule, world, WORLDS[world], gain, schedule)


def enumerate_world(rule, world, w, gain, schedule):
    simultaneous = schedule == "simultaneous"
    nodes, paths = {}, {}

    def visit(prefix, mass):
        if len(prefix) == 4:
            paths[prefix] = mass
            return
        seen, likelihoods = ("", [1, 1]) if simultaneous else (prefix, mass)
        private, public = shifts(rule, w, seen, likelihoods)
        rows = [response(s + w.act, private, public, gain) for s in SIGNS]
        nodes[prefix] = [mass, *rows]
        for j, ballot in enumerate(BALLOTS, start=2):
            child = [m * (2 * rows[i][j] + rows[1-i][j]) / 3 for i, m in enumerate(mass)]
            visit(prefix + ballot, child)

    visit("", [1., 1.])
    return dict(rule=rule, world=world, gain=gain,
                schedule="simultaneous" if simultaneous else "sequential",
                inputs=asdict(w), nodes=nodes, paths=paths)


def grid():
    for rule, world, gain, schedule in product(RULES, WORLDS, GAINS, SCHEDULES):
        if world != "calibration" or schedule == "simultaneous":
            yield rule, world, gain, schedule


def bridge(guide):
    """C1 M with low standing and no ties. Order is A, C, silence."""
    look = {"A": .8, "C": .2}[guide]
    return [(look * a / 26 + (1 - look) * c / 16)
            for a, c in zip((12, 2, 12), (2, 2, 12))]

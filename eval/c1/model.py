"""C1 matched private decisions. The registered grid lives in c1-design.md."""

from itertools import permutations, product
from random import Random
from typing import NamedTuple


SEEDS = range(40000, 52000)
IDS = tuple(permutations(range(3)))  # physical IDs of A, B, C
RULES = ("O", "L", "F", "T", "D", "M")
GUIDES = ("A", "C")
HISTORIES = ("neutral", "goal", "skill", "unrelated")
SCENES = tuple((history, access) for history in HISTORIES
               for access in ("shared", "blocked", "outage")
               if access != "outage" or history == "goal")
CELLS = tuple((rule, *scene, guide) for rule, scene, guide in product(RULES, SCENES, GUIDES))


class Settings(NamedTuple):
    focus: float = .80
    obstacle: float = 6
    salience: float = 2


GRID = {
    "reference": Settings(),
    "focus65": Settings(focus=.65),
    "focus95": Settings(focus=.95),
    "obstacle3": Settings(obstacle=3),
    "obstacle9": Settings(obstacle=9),
    "salience1.5": Settings(salience=1.5),
    "salience3": Settings(salience=3),
}


class Block(NamedTuple):
    ids: tuple
    flags: tuple  # high A, B, C, ally AB, AC, BC
    look: float
    nominate_b: float
    nominate_a: float


def block(seed):
    rng = Random(seed)
    flags = tuple(int(rng.random() < .5) for _ in range(6))
    return Block(IDS[(seed-SEEDS.start) % 6], flags, rng.random(), rng.random(), rng.random())


def base(high, ally):
    return (2 if high else 1) * (.5 if ally else 1)


def choice(first, second, w1, w2, draw):
    """Candidates in physical ID order followed by abstention."""
    mark = draw * (w1 + w2 + 12)
    if mark < w1:
        return first
    return second if mark < w1 + w2 else "-"


def response(b, weight_a, weight_c):
    if b.ids[0] < b.ids[2]:
        return choice("A", "C", weight_a, weight_c, b.nominate_b)
    return choice("C", "A", weight_c, weight_a, b.nominate_b)


def reverse(b):
    _, high_b, high_c, ab, ac, _ = b.flags
    wb, wc = base(high_b, ab), base(high_c, ac)
    if b.ids[1] < b.ids[2]:
        return choice("B", "C", wb, wc, b.nominate_a)
    return choice("C", "B", wc, wb, b.nominate_a)


def attention(b, rule, history, guide, focus):
    # No access input. Both possible guides are visible.
    focused = (history == "goal" and rule in ("M", "D") or
               history in ("goal", "skill") and rule == "T" or
               history != "neutral" and rule == "F")
    first, second = ("A", "C") if b.ids[0] < b.ids[2] else ("C", "A")
    prob = (focus if guide == first else 1-focus) if focused else .5
    return first if b.look < prob else second


def perceive(rule, access, look):
    if look == "A" and (access == "blocked" or rule == "D" and access == "outage"):
        return "A"
    return "-"


def decision(b, rule, history, access, guide, config):
    """Trace in temporal order. Look, attribution, private nomination."""
    look = attention(b, rule, history, guide, config.focus)
    perceived = perceive(rule, access, look)
    high_a, _, high_c, ab, _, bc = b.flags
    a, c = base(high_a, ab), base(high_c, bc)
    if rule == "L" and history != "neutral":
        if guide == "A":
            a *= config.salience
        else:
            c *= config.salience
    if access != "shared":
        a *= 2
        c *= 2
    if perceived == "A":
        a *= config.obstacle
    return look + perceived + response(b, a, c)


def trial(seed):
    b = block(seed)
    # A has the same inputs in every cell. Store this single shared decision once.
    traces = {name: "".join(decision(b, *cell, config) for cell in CELLS)
              for name, config in GRID.items()}
    return dict(seed=seed, ids=list(b.ids), flags=list(b.flags), draws=list(b[2:]),
                reverse=reverse(b), traces=traces)

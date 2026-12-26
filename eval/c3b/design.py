"""Public design. Only the inference menu and assigned cues are available here."""

from itertools import product

from eval.c3.design import BASE, PROBES, LABELS as PRIOR, Scene

LABELS = PRIOR + ("R", "U")
BUDGETS = (24, 48, 96)
CUTOFFS = (.80, .65, .50, 0.)
VIEWS = ("votes", "reports")
ARMS = ("N", "C", "X")


def panel(opening, dose):
    if dose == 1:
        return {}
    return {"panel": "random", "side": 1 if opening == "A" else -1}


SOCIAL = {
    (opening, dose, named): Scene(opening, 0, 0, 0, named=named, **panel(opening, dose))
    for opening, dose, named in product("AC", (1, 4), (True, False))
}
HISTORY = {
    (lesson, guide, blocked, dose): Scene("A", -1, 1, 0, lesson, guide, blocked,
                                         **panel("A", dose))
    for lesson, guide, blocked, dose in product(("goal", "unrelated"), (1, -1),
                                                 (True, False), (1, 4))
}
BLOCKS = {
    "N": tuple(w for w in SOCIAL.values() for _ in range(3)),
    "C": tuple(w for w in BASE + PROBES for _ in range(3)),
    "X": (*SOCIAL.values(), *HISTORY.values()),
}
ALL = tuple(dict.fromkeys(w for block in BLOCKS.values() for w in block))
SCHEDULE = tuple(w for block in BLOCKS.values() for w in block * 4)

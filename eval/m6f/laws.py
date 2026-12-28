"""Registered M6f probability laws. One million integer units per arm."""

from itertools import product

import numpy as np

UNIT = 1_000_000
TRIALS = 4096
SIZES = (400, 1600, 6400)
PANELS = "ELOF"
RETENTION = {
    "I": (80, 80, 80, 80), "A": (80, 20, 80, 20),
    "H": (80, 80, 80, 80), "G": (80, 35, 80, 35),
    "D": (80, 80, 20, 20), "P": (80, 80, 80, 80),
    "W": (80, 80, 80, 80), "N": (20, 20, 20, 20),
}
WORLDS = "".join(RETENTION)
ROWS = ("base", "half", "zero", "mix", "outage", "source", "one", "three", "unequal", "joint")
FULL = tuple(product(PANELS, "RTJ", range(2), range(2)))
CORE = tuple(row for row in FULL if row[0] in "EL" and row[1] in "TJ")
JOBS = tuple((stage, i, j) for stage, labels in enumerate((WORLDS, ROWS, ROWS), 1)
             for i in range(len(labels)) for j in range(3))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def arm(panel, task, strong, shown, rule):
    points = ((4, 4, 8) if panel == "F" else (6, 8, 10))["RTJ".index(task)]
    if rule == "W" and panel != "O" and task == "T":
        points = 1
    gain = shown*points*10000
    if not strong:
        return 350000+gain, 350000-gain, 300000
    retention = 50 if rule == "P" else 20
    if task == "J":
        retention = 50 if rule == "half" else RETENTION[rule][PANELS.index(panel)]
    kept = gain*retention//100
    require((gain-kept) % 4 == 0, "redirect not integral")
    returned = (gain-kept)//4
    return 70000+kept, 420000-gain+returned, 510000+3*returned


def timing(rule, cells=FULL):
    return np.array([arm(*cell, rule) for cell in cells], dtype=np.int64)


def probes(rule):
    recall = {"D": (900000, 550000), "W": (600000, 450000)}.get(rule, (900000, 750000))
    return np.array([625000 if rule == "G" else 500000, *recall])


def profile(rule):
    return np.r_[timing(rule)[:, 0], probes(rule)]


def law(stage, label):
    """Return complete arm masses, missing rates and shared-source flag."""
    if stage == 1:
        cells = timing(label)
    elif stage == 2:
        cells = timing({"half": "half", "zero": "N"}.get(label, "I"), CORE)
        if label == "mix":
            cells = (cells+timing("A", CORE))//2
    else:
        vs = {"half": 40, "mix": 40, "zero": 35}.get(label, 45)
        cells = np.array([(v, 70-v, 30) for v in (35, 35, 35, vs)])*10000
    if label in ("outage", "joint"):
        cells[1::2] = (3*cells[1::2]+cells[::2])//4
    loss = np.full(len(cells), {"one": 10000, "three": 30000}.get(label, 0))
    if label in ("unequal", "joint"):
        loss[::2], loss[1::2] = 10000, 30000
    shared = label in ("source", "joint")
    require((cells.sum(1) == UNIT).all() and (cells >= 0).all(), "invalid arm")
    if shared:
        require((cells[:, :2] >= 30000).all(), "source shift")
    return cells, loss, shared

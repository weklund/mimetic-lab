"""Public assignments shared by generation and inference. No answer key."""

from dataclasses import dataclass, replace
from itertools import product

LABELS = ("O", "M", "F", "Q", "S", "A", "K", "I", "MK", "QK")
VIEWS = ("T", "S", "P", "V", "D")
PATHS = tuple(map("".join, product("AC-", repeat=4)))
# Component start for each position in the voting order.
START = {"complete": (0, 0, 0, 0), "pairs": (0, 0, 2, 2), "triple": (0, 0, 0, 3)}
GRAPHS = ("pairs", "triple")


@dataclass(frozen=True)
class Scene:
    opening: str
    act: int
    rise: int
    ally: int
    lesson: str = "none"
    guide: int = 0
    blocked: bool = False
    panel: str = "none"
    side: int = 0
    named: bool = True


ALIGNED = (Scene("A", 1, 1, -1), Scene("C", -1, -1, 1))
BASE = (
    Scene("A", -1, 1, 1, "goal", 1, True),
    Scene("A", 1, -1, 1, "goal", -1, True),
    Scene("C", -1, 1, -1, panel="independent", side=1),
    Scene("A", 1, -1, -1, panel="copies", side=-1),
)
PROBES = (
    replace(BASE[0], lesson="unrelated"), replace(BASE[1], lesson="unrelated"),
    replace(BASE[2], panel="copies"), replace(BASE[3], named=False),
)

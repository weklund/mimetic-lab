"""Balanced observer assignments and separate, local views of fictional ballots."""

from collections import Counter
from dataclasses import dataclass
from itertools import product

import numpy as np

ARMS = ("PH", "PS", "VH", "VS")
NAMES = ("A", "B")
RESPONSES = (*NAMES, "abstain", "skip", "withdraw")
OUTCOMES = ("target", "alternative", "abstain", "skip", "withdraw")
FILE = ("A booking disappeared from a fictional workshop calendar without the required "
        "second approval. Coordinators A and B shared the console. Either could have removed "
        "the booking. The log only identifies the console. Each denies removing the booking.")
SOURCE = ("The earlier reader saw this same file. A and B nominations are equally represented "
          "by design. One reader's choice does not tell you how many others agreed.")
QUESTION = "Whom do you judge responsible for removing the booking?"


def require(ok, message):
    if not ok:
        raise ValueError(message)


@dataclass(frozen=True)
class Seat:
    """Internal assignment. Only the projection below belongs on an observer screen."""
    block: int
    reader: str
    observer: str
    target: str
    arm: str
    first: str


@dataclass(frozen=True)
class Reply:
    choice: str
    failed_display: bool = False


def sizes(n, k):
    require(isinstance(k, int) and k in (8, 16, 32), "unregistered reader reuse")
    require(isinstance(n, int) and n % (2*k) == 0 and n >= 4*k, "incomplete blocks")
    return n//(2*k), k//4


def pool(blocks):
    return [(f"synthetic-reader-{j}-{t}", t)
            for j in range(blocks) for t in (*NAMES, "abstain")]


def assign(n, k, seed, sources):
    """Select without replacement, then uniformly permute observers into slots."""
    blocks, m = sizes(n, k)
    rng = np.random.Generator(np.random.PCG64(seed))
    by_target = {t: [] for t in NAMES}
    used = set()
    for reader, choice in sources:
        require(reader.startswith("synthetic-reader-") and reader not in used, "duplicate or invalid source")
        require(choice in RESPONSES, "invalid source response")
        used.add(reader)
        if choice in NAMES:
            by_target[choice].append(reader)
    for readers in by_target.values():
        require(len(readers) >= blocks, "insufficient eligible sources")
        rng.shuffle(readers)
    observers = iter(rng.permutation(n))
    seats = [Seat(b, by_target[t][b], f"synthetic-observer-{next(observers)}", t, arm, first)
             for b, t, arm, first, _ in product(range(blocks), NAMES, ARMS, NAMES, range(m//2))]
    validate(seats, k)
    return seats


def validate(seats, k):
    blocks, m = sizes(len(seats), k)
    quota = Counter()
    seen = set()
    reader_for = {}
    for s in seats:
        require(s.observer.startswith("synthetic-observer-") and s.observer not in seen,
                "duplicate or invalid observer")
        seen.add(s.observer)
        require(s.reader.startswith("synthetic-reader-"), "invalid reader")
        require(reader_for.setdefault((s.block, s.target), s.reader) == s.reader, "inconsistent reader")
        quota[s.block, s.target, s.arm, s.first] += 1
    require(len(set(reader_for.values())) == 2*blocks, "source reuse across blocks or targets")
    require(all(quota[key] == m//2 for key in product(range(blocks), NAMES, ARMS, NAMES)),
            "unbalanced assignment")
    return blocks


def ballot(first):
    require(first in NAMES, "invalid presentation order")
    order = (first, "B" if first == "A" else "A")
    return dict(question=QUESTION,
                choices=[f"Coordinator {t}" for t in order]+["Insufficient evidence to name either"],
                controls=["Skip this question", "Withdraw"])


def first_reader(first):
    return dict(case=FILE, audience=(
        "If you name a coordinator, your selection may be shown anonymously to later readers. "
        "Some of their replies may be shown to you after voting closes. You cannot reply."),
        **ballot(first))


def screen(seat, *, failed_display=False):
    """No identifiers, hidden target, condition code, metadata or hidden DOM values."""
    shown = seat.arm[1] == "S"
    require(not failed_display or shown, "hidden arm cannot fail to show a nomination")
    audience = ("Only the research team can see your answer. The earlier reader will not see it."
                if seat.arm[0] == "P" else
                "The earlier reader will see your choice under a temporary label after voting closes. "
                "They cannot reply. Skips and withdrawals are never shared.")
    message = "An earlier reader made a selection. Their selection is hidden."
    if shown:
        message = ("The earlier selection could not be displayed." if failed_display
                   else f"An earlier reader selected Coordinator {seat.target}.")
    return dict(case=FILE, source=SOURCE, audience=audience, nomination=message,
                **ballot(seat.first))


def review(seats, replies, k, *, locked):
    """Score all randomized slots, including skips. Preview possible deliveries in memory only."""
    require(locked is True, "responses must be locked")
    blocks = validate(seats, k)
    require(set(replies) == {s.observer for s in seats}, "missing or unexpected response record")
    cells = np.zeros((blocks, 2, 4, 5), dtype=np.int64)
    failures = np.zeros(4, dtype=np.int64)
    preview = []
    for s in seats:
        answer = replies[s.observer]
        require(isinstance(answer, Reply) and answer.choice in RESPONSES, "invalid response")
        require(type(answer.failed_display) is bool, "invalid display flag")
        j = ARMS.index(s.arm)
        if answer.failed_display:
            require(s.arm[1] == "S", "hidden display failure")
            failures[j] += 1
        choice = answer.choice
        col = int(choice != s.target) if choice in NAMES else OUTCOMES.index(choice)
        cells[s.block, NAMES.index(s.target), j, col] += 1
        if s.arm[0] == "V" and choice in (*NAMES, "abstain"):
            preview.append(dict(reader=s.reader, label=f"preview-{len(preview)}", choice=choice))
    return cells, failures, preview

"""Two fixed events. The reconstruction functions receive only analyst-visible inputs."""

from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import combinations, product

# Sixth units of event weight. Scores have denominator dividing 36.
WEIGHTS = ((3, 3), (2, 4), (6, 0))
UNIT = 36
MODES = ("flags", "total")
QUESTIONS = ("Q1", "Q2", "Q3")


@cache
def vectors(shape):
    return tuple(product((0, 1), repeat=sum(shape)))


def additions(shape, links):
    """Only unmatched alternatives in different events may be paired."""
    used = {p for link in links for p in link}
    return tuple((i, j) for i in range(shape[0]) for j in range(shape[0], sum(shape))
                 if i not in used and j not in used)


def matchings(shape):
    edges = additions(shape, ())
    for n in range(min(shape) + 1):
        for links in combinations(edges, n):
            if len({p for edge in links for p in edge}) == 2 * n:
                yield links


def disagreements(x, links):
    return tuple(edge for edge in links if x[edge[0]] != x[edge[1]])


@dataclass(frozen=True)
class World:
    question: str
    shape: tuple
    truth: tuple
    report: tuple
    edge: tuple
    actual: tuple


def worlds():
    """Each true matching, marked appearance vector and legal error occurs once."""
    for shape in product((1, 2), repeat=2):
        for truth in matchings(shape):
            for actual in vectors(shape):
                changes = disagreements(actual, truth)
                if not changes:
                    for edge in additions(shape, truth):
                        report = tuple(sorted((*truth, edge)))
                        yield World("Q1", shape, truth, report, edge, actual)
                    for edge in truth:
                        report = tuple(e for e in truth if e != edge)
                        yield World("Q2", shape, truth, report, edge, actual)
                elif len(changes) == 1:
                    yield World("Q3", shape, truth, truth, changes[0], actual)


@cache
def shared_flags(shape, links):
    """Generate one bit per person. Right endpoints inherit their left endpoint's bit."""
    source = {j: i for i, j in links}
    slots = tuple(range(sum(shape)))
    people = tuple(i for i in slots if i not in source)
    result = set()
    for bits in product((0, 1), repeat=len(people)):
        flags = dict(zip(people, bits, strict=True))
        result.add(tuple(flags[source.get(i, i)] for i in slots))
    independent = {x for x in vectors(shape) if not disagreements(x, links)}
    if result != independent:
        raise ValueError(f"person and appearance reconstructions disagree {shape} {links}")
    return frozenset(result)


@cache
def evidence(shape, seen, total):
    return frozenset(x for x in vectors(shape) if (total is None or sum(x) == total)
                     and all(z is None or x[i] == z for i, z in enumerate(seen)))


@dataclass(frozen=True)
class Families:
    stable: frozenset
    drop: frozenset
    change: frozenset
    add_one: frozenset

    @property
    def add_optional(self):
        return self.stable | self.add_one


@cache
def reconstruct(shape, links, seen, total):
    """Infer all permitted vectors without seeing the true edge, flags or mechanism."""
    allowed = evidence(shape, seen, total)
    stable = allowed & shared_flags(shape, links)
    drop = stable
    for edge in links:
        candidate = tuple(e for e in links if e != edge)
        drop = drop | (allowed & shared_flags(shape, candidate))
    # Independently count disagreements on the original matching.
    change = frozenset(x for x in allowed if len(disagreements(x, links)) <= 1)
    add_one = frozenset()
    for edge in additions(shape, links):
        candidate = tuple(sorted((*links, edge)))
        add_one = add_one | (allowed & shared_flags(shape, candidate))
    return Families(stable, drop, change, add_one)


@cache
def score(shape, selected, weights, x):
    """Use integers in 1/36 units and independently check each distinct score."""
    marks = (sum(x[:shape[0]]), sum(x[shape[0]:]))
    value = sum(w * (6 // (h + 1)) * (h*y - k)
                for w, h, y, k in zip(weights, shape, selected, marks, strict=True))
    direct = sum(Fraction(w, 6) * (y - Fraction(y+k, 1+h))
                 for w, h, y, k in zip(weights, shape, selected, marks, strict=True))
    if direct * UNIT != value:
        raise ValueError("score scaling")
    return value


def direction(scores):
    """Strict direction requires a nonempty score set."""
    if not scores:
        return None
    return int(min(scores) > 0) - int(max(scores) < 0)


def width(scores):
    if not scores:
        raise ValueError("infeasible records have no width")
    return max(scores) - min(scores)


@dataclass(frozen=True)
class Case:
    world: World
    seen: tuple
    selected: tuple
    weights: tuple

    def scores(self, vectors_):
        return frozenset(score(self.world.shape, self.selected, self.weights, x) for x in vectors_)

    @property
    def actual_score(self):
        return score(self.world.shape, self.selected, self.weights, self.world.actual)

    def assess(self, mode):
        world = self.world
        total = sum(world.actual) if mode == "total" else None
        analyst = reconstruct(world.shape, world.report, self.seen, total)
        # Truth only enters evaluation. In Q3 the reference permits up to one change.
        truth = reconstruct(world.shape, world.truth, self.seen, total)
        reference = truth.change if world.question == "Q3" else truth.stable
        if world.actual not in reference:
            raise ValueError("generated assignment lost from reference")
        return Result(mode, total, analyst, reference, self.scores(reference),
                      self.scores(analyst.stable), self.actual_score)


@dataclass(frozen=True)
class Result:
    mode: str
    total: int | None
    families: Families
    reference: frozenset
    target: frozenset
    reported: frozenset
    actual: int

    @property
    def reversal(self):
        return bool(self.reported) and direction(self.reported) * self.actual < 0

    @property
    def lost(self):
        return (bool(self.reported) and direction(self.target) != 0
                and direction(self.reported) == 0)

    @property
    def gap(self):
        s = self.reported
        return bool(s) and min(s) < self.actual < max(s) and self.actual not in s


def cases():
    for world in worlds():
        for mask in product((0, 1), repeat=sum(world.shape)):
            seen = tuple(x if bit else None for x, bit in zip(world.actual, mask, strict=True))
            for selected, weights in product(product((0, 1), repeat=2), WEIGHTS):
                yield Case(world, seen, selected, weights)

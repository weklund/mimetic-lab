"""Exploratory E3h follow-ups. Read the archive without changing registered scores."""

from collections import Counter
import gzip
import json

from eval.e2.model import NONE, State, World, prestige
from .__main__ import ROOT, verify
from .model import (N, RULES, WINDOW, Memory, exact, ordinary, step, stream,
                    withdraw)
from .score import cell


def target(path):
    # Each path stops at the first exact ballot or the observation limit.
    return exact(path["ballots"][-1])


def retaliation(paths, seed, counts):
    before = target(paths["keep_withdraw_A"])
    after = target(paths["keep_withdraw_C"])
    if cell(before, after) != "switch":
        return
    counts["switches"] += 1
    ballots = paths["keep_withdraw_C"]["ballots"]
    [(h, w)] = [(i, j) for i, j in enumerate(ballots[0]) if j != NONE]
    if before == w and after == h:
        counts["recipient_to_accuser"] += 1
        proposed = stream(seed, 4).random((N, N))[w, h] < .50
        counts["immediate_proposal_and_public_reply"] += int(proposed and ballots[1][w] == h)
    if after not in (h, w):
        counts["third_person"] += 1


def history_proposals(world, state, memory, x, draws, extra):
    """Count people still desiring X at each directed proposal from X history."""
    if world.holders[x] != NONE:
        return []
    ranks = prestige(world, state.models)
    eligible, _ = ordinary(world, state, draws.copy(), ranks, memory)
    desires = []
    for (u, v), objects in memory.history.items():
        if x not in objects or (u, v) in eligible or abs(ranks[u] - ranks[v]) > RULES.tau:
            continue
        for i, j in ((u, v), (v, u)):
            if extra[i][j] < RULES.eta:
                desires.append(sum(state.desires[k] == x for k in (i, j)))
    return desires


def trace(record, rule, path):
    """Replay an erased path. Check each event against the update that consumed it."""
    fork = record["fork"]
    world = World(**fork["world"])
    state = State(**fork["state"])._replace(targets=[NONE]*N)
    x = fork["plan"]["x"]
    memory = Memory()
    seed = record["seed"]
    updates, extra, invites = (stream(seed, k) for k in (1, 4, 5))
    updates.random((len(record["targets"]), N, 9))
    totals = Counter()
    desires = []
    pre_invite = {}
    first_status = None
    victim = target(path)
    for t, votes in enumerate(path["ballots"][1:], 1):
        if t == WINDOW + 1:
            world = withdraw(world, x, rule, memory)
        draws = updates.random((N, 9)).tolist()
        proposals = extra.random((N, N))
        history = []
        if rule == "B":
            history = history_proposals(world, state, memory, x, draws, proposals)
        sanctions = [(r, d) for r, d in memory.pending if proposals[r, d] < .50]
        if first_status is None and any(d == victim for _, d in sanctions):
            # Compare every teacher in the first sanction round for this pupil.
            first_status = all(pre_invite[r, d] for r, d in sanctions if d == victim)
        old = state
        state, events = step(world, old, rule, memory, x, draws, proposals, invites.random(N))
        if (state.targets != votes or events["x_after"] != len(history)
                or events["sanction"] != len(sanctions)):
            raise ValueError(f"replay mismatch at seed {seed}, {rule}, +{t}")
        if rule == "D":
            ranks = prestige(world, old.models)
            pre_invite = {(r, d): ranks[d] >= ranks[r] for r, d in memory.pending}
        desires.extend(history)
        totals.update(events)
    if totals != Counter(path["counts"]):
        raise ValueError(f"event totals differ at seed {seed}, {rule}")
    return desires, first_status


def rivalry(record, paths, counts):
    b, k = paths["erase_withdraw_B"], paths["erase_withdraw_K"]
    if not b["counts"]["x_after"]:
        if b["ballots"] != k["ballots"]:
            raise ValueError("X history changed ballots without an X proposal")
        return
    desires, _ = trace(record, "B", b)
    counts["paths"] += 1
    counts["proposals"] += len(desires)
    for i, key in enumerate(("neither", "one", "both")):
        counts[key] += desires.count(i)
    counts["paths_without_shared_desire"] += min(desires) < 2
    counts["paths_with_neither"] += 0 in desires
    counts["changed_ballots"] += b["ballots"] != k["ballots"]
    outcome = cell(target(k), target(b))
    counts[outcome] += 1
    counts["switch_with_both_at_every_proposal"] += outcome == "switch" and min(desires) == 2


def sanctions(record, paths, counts):
    control, treated = paths["erase_withdraw_I"], paths["erase_withdraw_D"]
    if cell(target(control), target(treated)) != "switch":
        return
    counts["switches"] += 1
    _, status = trace(record, "D", treated)
    counts["target_received_proposal"] += status is not None
    counts["already_at_least_as_prestigious"] += status is True
    counts["ballots_differed_before_withdrawal"] += (
        control["ballots"][:WINDOW+1] != treated["ballots"][:WINDOW+1])


def analyze():
    c, b, d = Counter(), Counter(), Counter()
    with gzip.open(ROOT / "trials.jsonl.gz") as raw:
        for line in raw:
            record = json.loads(line)
            fork = record["fork"]
            if fork and fork["paths"]:
                paths = fork["paths"]
                retaliation(paths, record["seed"], c)
                rivalry(record, paths, b)
                sanctions(record, paths, d)
    return dict(retaliation=c, rivalry=b, sanctions=d)


if __name__ == "__main__":
    verify()
    print(json.dumps(analyze(), indent=2))

"""E3c eligibility, first identities, one paired observation per seed and comparison."""

from collections import Counter
from math import comb

from eval.e2.model import NONE, State
from eval.e3.model import FOLLOW, control_draws, remove
from eval.e3.score import check, verdict
from eval.e3b.score import GROUPS, entry, leader
from .model import ARMS, BRANCHES, N, attributes, candidates, keys, start

ATTRIBUTES = {"L27": "prestige", "L28": "degree", "L29": "prior"}
CLAIMS = ("L25", "L26", *ATTRIBUTES)
CATEGORIES = ("a", "b", "w", "h", "another", "none")
PAIR_TYPES = ("both_follow", "reversed", "same", "other_switch",
              "only_a", "only_b", "neither")


def first_events(path, v, h, recipient):
    expected = [NONE] * N
    expected[h] = recipient
    if len(path) != FOLLOW + 1 or path[0] != expected:
        raise ValueError("wrong intervention or path length")
    gone = {v}
    check(path[0], N, gone)
    crossing = focus = hit = exact = None
    for t, votes in enumerate(path[1:], 1):
        check(votes, N, gone)
        target, count = leader(votes)
        if crossing is None and count >= 31:
            crossing, focus = t, target
        if hit is None and count == 38:
            hit, exact = t, target
    return dict(crossing=crossing, focus=focus, hit=hit, exact=exact)


def pairing(a, b, first, second):
    if first is None:
        return "neither" if second is None else "only_b"
    if second is None:
        return "only_a"
    if first == second:
        return "same"
    if (first, second) == (a, b):
        return "both_follow"
    if (first, second) == (b, a):
        return "reversed"
    return "other_switch"


def measure(record):
    n, seed, arm = record["n"], record["seed"], record["arm"]
    inputs, world, _, _ = start(n, seed, arm)
    if any(record[k] != value for k, value in inputs.items()):
        raise ValueError("unregistered inputs")
    history, fork = record["targets"], record["fork"]
    kind, v, h, w = entry(history)
    row = dict(n=n, seed=seed, arm=arm, entry=kind, trigger=None if v is None else len(history),
               victim=v, holdout=h, other=w)
    if kind != "accusation":
        if fork is not None:
            raise ValueError("unexpected branches")
        return row
    if not fork or set(fork["paths"]) != set(BRANCHES):
        raise ValueError("expected four branches")
    state = State(**fork["trigger"])
    if state.targets != history[-1]:
        raise ValueError("wrong trigger ballot")
    _, repairs = control_draws(N, seed)
    live, post = remove(world, state, v, repairs[0])
    if (live._asdict(), post._asdict()) != (fork["world"], fork["state"]):
        raise ValueError("wrong common post-removal state")
    a, b = candidates(seed, v, h, w)
    features = attributes(live, post, history, (a, b))
    if (a, b, features) != (fork["a"], fork["b"], fork["features"]):
        raise ValueError("wrong recipients or attributes")
    row.update(a=a, b=b)
    for label, values in zip(("a", "b"), features, strict=True):
        row.update({label + "_" + k: x for k, x in values.items()})
    for name, recipient in (("name_a", a), ("name_b", b), ("original", w), ("erase", NONE)):
        metrics = first_events(fork["paths"][name], v, h, recipient)
        row.update({name + "_" + k: x for k, x in metrics.items()})
    first, second = row["name_a_exact"], row["name_b_exact"]
    row.update(pair=pairing(a, b, first, second),
               gain_a=int(first == a) - int(second == a),
               gain_b=int(second == b) - int(first == b))
    return row


def compare(claim, values, rank=None):
    """L25 inputs are twice the average gain. L26 scores every paired hit."""
    m = len(values)
    scale = 2 if claim == "L25" else 1
    majority = claim == "L26"
    threshold = 50 if majority else (20 if claim == "L25" else 10)
    wins = sum(x > 0 for x in values)
    losses = m - wins if majority else sum(x < 0 for x in values)
    d = wins + losses
    num = sum(comb(d, k) for k in range(wins, d + 1))
    den = 1 << d
    score = 100 * sum(values)
    meets = 2 * wins > m if majority else score >= threshold * m * scale
    return dict(claim=claim, rank=rank, observations=m, wins=wins, ties=m-d, losses=losses,
                effect=score/(m*scale) if m else None, threshold=threshold,
                p=num/den, passed=(meets and 640*num <= den) if m >= 40 else None)


def ranked(rows, attribute):
    lower, higher = [], []
    for row in rows:
        a, b = row["a_" + attribute], row["b_" + attribute]
        if a == b:
            continue
        low, high = ("a", "b") if a < b else ("b", "a")
        lower.append(row["gain_" + low])
        higher.append(row["gain_" + high])
    return lower, higher


def frequencies(rows, field):
    count = Counter()
    for r in rows:
        labels = {r["a"]: "a", r["b"]: "b", r["other"]: "w", r["holdout"]: "h", None: "none"}
        count[labels.get(r[field], "another")] += 1
    return {key: count[key] for key in CATEGORIES}


def cell(arm, starts):
    coverage = Counter(r["entry"] for r in starts)
    rows = [r for r in starts if r["entry"] == "accusation"]
    pairs = Counter(r["pair"] for r in rows)
    both = [r for r in rows if r["name_a_hit"] is not None and r["name_b_hit"] is not None]
    tests = [compare("L25", [r["gain_a"] + r["gain_b"] for r in rows]),
             compare("L26", [int(r["pair"] == "both_follow") for r in both])]
    ties = {}
    for claim, attr in ATTRIBUTES.items():
        low, high = ranked(rows, attr)
        ties[attr] = len(rows) - len(low)
        tests.extend((compare(claim, low, "lower"), compare(claim, high, "higher")))
    events = {branch: {event: frequencies(rows, branch+"_"+event) for event in ("focus", "exact")}
              for branch in BRANCHES}
    return (dict(arm=arm, coverage={k: coverage[k] for k in GROUPS},
                 identities={k: pairs[k] for k in PAIR_TYPES}, attribute_ties=ties,
                 events=events), [dict(arm=arm, **t) for t in tests])


def summarize(records):
    rows, cells, checks = [], [], []
    for key, r in zip(keys(), records, strict=True):
        if key != (r["n"], r["seed"], r["arm"]):
            raise ValueError("wrong key or trial order")
        rows.append(measure(r))
    for arm in ARMS:
        summary, tests = cell(arm, [r for r in rows if r["arm"] == arm])
        cells.append(summary)
        checks.extend(tests)
    results = dict(trials=len(rows), eligible=sum(c["coverage"]["accusation"] for c in cells),
                   cells=cells, checks=checks,
                   verdicts={k: verdict([c for c in checks if c["claim"] == k]) for k in CLAIMS})
    columns = dict.fromkeys(k for row in rows for k in row)
    return results, [columns | row for row in rows]

"""Check E3d paths from ballots and make seven decisions at the seed level."""

from collections import Counter
from math import comb

from eval.e2.model import NONE, State
from eval.e3.model import FOLLOW, control_draws, remove
from eval.e3.score import check
from eval.e3b.score import GROUPS, entry, leader
from .model import ARMS, FORECASTS, N, PRIMARY, forecasts, keys, start

KINDS = ("no_hits", "partial", "different", "invariant")
REPEATS = ("no_hits", "partial", "different", "new_id", "same_id")
CLAIMS = ("L30", *FORECASTS, "L36")


def endpoint(ballots, v, h, recipient):
    initial = [NONE] * N
    initial[h] = recipient
    if not 2 <= len(ballots) <= FOLLOW + 1 or ballots[0] != initial:
        raise ValueError("wrong intervention or horizon")
    for t, votes in enumerate(ballots):
        check(votes, N, {v})
        target, n = leader(votes)
        if n == N - 2:
            if t != len(ballots) - 1:
                raise ValueError("continued past first exact hit")
            return target, t
    if len(ballots) != FOLLOW + 1:
        raise ValueError("truncated miss")
    return None, None


def classify(ids):
    counts = Counter(i for i in ids if i is not None)
    hits = counts.total()
    largest = max(counts.values(), default=0)
    if not hits:
        kind = "no_hits"
    elif hits < N - 1:
        kind = "partial"
    elif len(counts) > 1:
        kind = "different"
    else:
        kind = "invariant"
    return dict(kind=kind, hits=hits, distinct=len(counts), largest=largest,
                target=next(iter(counts)) if kind == "invariant" else None)


def observe(paths, v, h):
    recipients = [NONE, *sorted(set(range(N)) - {v, h})]
    if [p["recipient"] for p in paths] != recipients:
        raise ValueError("missing, duplicated or reordered recipient")
    results = [endpoint(p["ballots"], v, h, p["recipient"]) for p in paths]
    summary = classify([i for i, _ in results])
    # Slots correspond to abstention then ascending legal recipient IDs.
    summary.update(targets=" ".join(str(i) if i is not None else "-" for i, _ in results),
                   rounds=" ".join(str(t) if t is not None else "-" for _, t in results),
                   updates=sum(t or FOLLOW for _, t in results))
    return summary


def measure(record):
    n, seed, arm = record["n"], record["seed"], record["arm"]
    inputs, world, _, _ = start(n, seed, arm)
    if any(record[k] != val for k, val in inputs.items()):
        raise ValueError("unregistered inputs")
    history, fork = record["targets"], record["fork"]
    kind, v, h, w = entry(history)
    row = dict(n=n, seed=seed, arm=arm, entry=kind, trigger=len(history) if v is not None else None,
               removed=v, accuser=h, original=w)
    if kind != "accusation":
        if fork is not None:
            raise ValueError("unexpected follow-up")
        return row
    if not fork:
        raise ValueError("missing sweep")
    state = State(**fork["trigger"])
    if state.targets != history[-1]:
        raise ValueError("wrong trigger ballot")
    _, repairs = control_draws(n, seed)
    live, post = remove(world, state, v, repairs[0])
    if (live._asdict(), post._asdict()) != (fork["world"], fork["state"]):
        raise ValueError("incorrect repair")
    frozen = forecasts(live, post.models, post.desires, history[:-1], seed, arm)
    if fork["forecasts"] != frozen:
        raise ValueError("wrong pre-vote ranking")
    row.update(observe(fork["paths"], v, h))
    target = row["target"]
    for rule, ranking in frozen["ranked"].items():
        row[rule + "_five"] = " ".join(map(str, ranking[:5]))
        row[rule + "_tie"] = int(frozen["ties"][rule])
        row[rule + "_hit"] = int(target in ranking[:5])
    if (target is None) != (fork["repeat"] is None):
        raise ValueError("repeat eligibility mismatch")
    if target is not None:
        row["role"] = "accuser" if target == h else "original" if target == w else "other"
        repeat = observe(fork["repeat"], v, h)
        if repeat["kind"] == "invariant":
            repeat["kind"] = "same_id" if repeat["target"] == target else "new_id"
        row.update({"repeat_" + k: x for k, x in repeat.items()})
    return row


def decision(claim, wins, total):
    if claim not in CLAIMS or not 0 <= wins <= total:
        raise ValueError("invalid decision")
    if claim == "L30":
        a, b, margin = 1, 20, 20 * wins > total
    elif claim == "L36":
        a, b, margin = 1, 2, 2 * wins > total
    else:
        a, b, margin = 5, 39, 4 * wins >= total
    # Sum the shorter side of the binomial, keeping the comparison exact.
    den = b ** total

    def mass(k):
        return comb(total, k) * a**k * (b-a)**(total-k)

    if 2 * wins <= total:
        tail = den - sum(mass(k) for k in range(wins))
    else:
        tail = sum(mass(k) for k in range(wins, total + 1))
    passed = margin and 140 * tail <= den
    status = "stated" if total < 40 else "reproduced" if passed else "refuted"
    return dict(claim=claim, wins=wins, observations=total, rate=wins/total if total else None,
                null=f"{a}/{b}", margin=margin, p=tail/den, status=status)


def tally(rows, column, labels):
    counts = Counter(r[column] for r in rows)
    return {label: counts[label] for label in labels}


def cell(arm, starts):
    rows = [r for r in starts if r["entry"] == "accusation"]
    common = [r for r in rows if r["kind"] == "invariant"]
    forecasts = {}
    for rule in FORECASTS.values():
        wins = sum(r[rule + "_hit"] for r in rows)
        forecasts[rule] = dict(wins=wins, conditional=wins/len(common) if common else None,
                               eligible_rate=wins/len(rows) if rows else None,
                               ties=sum(r[rule + "_tie"] for r in rows),
                               invariant_ties=sum(r[rule + "_tie"] for r in common))
    return dict(arm=arm, starts=len(starts), coverage=tally(starts, "entry", GROUPS),
                outcomes=tally(rows, "kind", KINDS),
                roles=tally(common, "role", ("accuser", "original", "other")),
                forecasts=forecasts, repeats=tally(common, "repeat_kind", REPEATS),
                paths=(len(rows)+len(common))*(N-1),
                updates=sum(r["updates"] + r.get("repeat_updates", 0) for r in rows))


def summarize(records):
    rows = []
    for key, record in zip(keys(), records, strict=True):
        if key != (record["n"], record["seed"], record["arm"]):
            raise ValueError("wrong seed or order")
        rows.append(measure(record))
    cells = {arm: cell(arm, [r for r in rows if r["arm"] == arm]) for arm in ARMS}
    main = cells[PRIMARY]
    count = main["outcomes"]["invariant"]
    tests = [decision("L30", count, main["coverage"]["accusation"])]
    tests.extend(decision(k, main["forecasts"][rule]["wins"], count)
                 for k, rule in FORECASTS.items())
    tests.append(decision("L36", main["repeats"]["same_id"], count))
    results = dict(trials=len(rows), primary=PRIMARY, cells=cells, checks=tests,
                   verdicts={t["claim"]: t["status"] for t in tests})
    columns = dict.fromkeys(k for row in rows for k in row)
    return results, [columns | row for row in rows]

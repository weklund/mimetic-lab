"""Post-run audit from the design. No imports from the simulation or scoring code."""

from concurrent.futures import ProcessPoolExecutor
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent
TRIALS = 4096
RULES = ("cs", "FMIPSWA", "NEVKHBX", "FLIJVKRMUZDX")
JOINT = np.array([16, 12, 16, 6, 12, 16, 12, 16])
# A different representation of the published seven panels. Judge, reliable
# signal, current audience, linkage and unresolved loss are distinct features.
ACTIVE = ((1, 3, 5, 6), (2, 4, 6, 7), (3, 4, 6), (3, 4, 6),
          (4, 5, 6, 7), (4,), (3, 4, 7), (2, 3, 4, 5, 6, 7))
ON = np.array([[cell in positions for cell in range(1, 8)] for positions in ACTIVE])
EXPECTED = JOINT[:, None]*ON
PROFILES = np.vstack((2*EXPECTED, 2*EXPECTED[7], EXPECTED[2]+EXPECTED[4],
                      12*ON[2], 24*(ON[1] & ON[6]))) // 2


def check(ok, label):
    if not ok:
        raise ValueError(f"M6e audit mismatch {label}")


def batches(seed, arms, n):
    rng = np.random.default_rng(seed)
    # Keep the registered draw boundaries. Splitting a uint16 RNG call can
    # discard a buffered value when sampling rejects an integer.
    for _ in range(TRIALS//32):
        yield rng.integers(0, 10000, (32, arms, n), dtype=np.uint16)


def calibration(i, j, n):
    # Construct the four bins directly, with the error applied at mass level.
    masses = np.stack([JOINT, 30-JOINT, 40-JOINT, 30+JOINT], axis=1)*100
    if i:
        masses = masses*9//10
        masses[:, 0] += 1000
    both, yes, union, _ = masses.cumsum(1).T.astype(np.uint16)
    result = []
    for u in batches([106650, 0, i, j], 8, n):
        ab = u < both[:, None]
        only_b = (u >= yes[:, None]) & (u < union[:, None])
        result.append(np.stack([(u < yes[:, None]).sum(2), (only_b | ab).sum(2), ab.sum(2)], 2))
    return np.concatenate(result)


def final_arms(stage, i):
    arms = []
    if stage == 1:
        # Unconditional increments, basis points. Avoid reusing retention code.
        strong = [(120, 160, 200, 160), (480, 640, 800, 0), (120, 160, 800, 0),
                  (300, 400, 800, 0), (480, 640, 800, 0), (120, 20, 800, 0),
                  (120, 160, 800, 0)][i]
        neutral = (600, 100 if i == 5 else 800, 1000, 800 if i == 0 else 0)
        for s, u in zip(strong, neutral, strict=True):
            abstain = 5100+3*(u-s)//4
            arms.extend([(3500, 3500, 3000), (3500+u, 3500-u, 3000),
                         (700, 4200, 5100), (700+s, 9300-s-abstain, abstain)])
    else:
        profile = ["22222", "26266", "22666", "22226", "22226", "22266", "22666"][i]
        for gain in profile+("22222" if i == 4 else profile):
            t = 1000+100*int(gain)
            arms.extend([(1000, 1000, 8000), (t, 1000, 9000-t)])
    return np.array(arms)


def final_scores(t, n, stage):
    # Work directly on shown and hidden frequencies. Test the standardized
    # contrasts, keeping exact counts for the strict two-point gate.
    p = t/n
    dif = (t[:, 1::2]-t[:, ::2]).T
    d = dif/n
    var = (p*(1-p)/n).reshape(TRIALS, -1, 2).sum(2).T

    def call(value, v):
        return (v > 0) & (value > 1.96*np.sqrt(v))

    def linear(*terms):
        return call(sum(w*d[k] for k, w in terms), sum(w*w*var[k] for k, w in terms))

    if stage == 1:
        c = d[5]*d[2]-d[3]*d[4]
        error = sum(d[a]**2*var[b] for a, b in ((2, 5), (5, 2), (3, 4), (4, 3)))
        sel = [2, 4]
        gate = ((dif[sel] > n//50) & (var[sel] > 0) & (1.96*np.sqrt(var[sel]) <= .04)).all(0)
        return dict(gated=gate & call(c, error), ungated=call(c, error), no_leverage=~gate,
                    raw=linear((5, 1), (3, -1)), rehearsal=linear((2, 1), (0, -1)),
                    highlight=linear((6, 1)))
    scores = {}
    for context, k in (("booking_", 0), ("benign_", 5)):
        a, b, c, e, f = range(k, k+5)
        scores[context+"past"] = linear((b, .5), (e, .5), (a, -.5), (c, -.5))
        scores[context+"current"] = linear((c, .5), (e, .5), (a, -.5), (b, -.5))
        scores[context+"joint"] = linear((e, 1), (b, -1), (c, -1), (a, 1))
        scores[context+"link"] = linear((f, 1), (e, -1))
    scores["link_gap"] = linear((4, 1), (3, -1), (9, -1), (8, 1))
    scores["link_both"] = scores["booking_link"] & scores["link_gap"]
    scores["endpoints"] = linear((4, 1), (0, -1))
    return scores


def check_tasks(row, stage, i, n):
    arms = final_arms(stage, i)
    targets = []
    no_action = np.zeros(len(arms), dtype=int)
    for u in batches(row["seed"], len(arms), n):
        targets.append((u < arms[:, 0, None].astype(np.uint16)).sum(2))
        no_action += (u >= (10000-arms[:, 2, None]).astype(np.uint16)).sum((0, 2))
    t = np.concatenate(targets)
    total = np.asarray(row["totals"])
    np.testing.assert_array_equal(total[:, 0], t.sum(0))
    np.testing.assert_array_equal(total[:, 2], no_action)
    check((total.sum(1) == TRIALS*n).all(), row["seed"])
    calls = final_scores(t, n, stage)
    check({k: int(v.sum()) for k, v in calls.items()} == row["events"], row["seed"])
    return len(calls)


def compatible(lo, hi, sample, n, margin, mode):
    # For each rule independently, intersect all the active restrictions at
    # once. Inactive cells must admit zero, even under the marginal analysis.
    a, b, joint = sample.T
    if mode == "marginal":
        bottom = np.maximum(a+b-n-2*margin, 0)
        top = np.minimum(np.minimum(a, b)+margin, n)
    else:
        bottom = np.maximum(joint-margin, 0)
        top = np.minimum(joint+margin, n)
    valid = []
    for k, active in enumerate(ON):
        bound = np.maximum(bottom[k], lo[:, active].max(1))
        ceiling = np.minimum(top[k], hi[:, active].min(1))
        zero = ((lo[:, ~active] <= 0) & (hi[:, ~active] >= 0)).all(1)
        valid.append(zero & (bound <= ceiling))
    return np.stack(valid)


def counterfactuals(counts, sample, n, margin, mode, i):
    loss = mode == "loss3"
    qty = counts[:, :, int(loss)].reshape(TRIALS, 7, 2)
    missing = n*3//100 if loss else 0
    drift = {"drift2": n//50, "drift5": n//20}.get(mode, 0)
    left = (qty-margin).clip(0, n)
    right = (qty+margin+missing).clip(0, n)
    choices = compatible(left[:, :, 1]-right[:, :, 0]-drift,
                         right[:, :, 1]-left[:, :, 0]+drift, sample, n, margin, mode)
    size = choices.sum(0)
    found = choices[i] if i < 8 else np.zeros(TRIALS, dtype=bool)
    stats = dict(empty=(size == 0).sum(), multiple=(size > 1).sum(),
                 correct=(size[found] == 1).sum(), wrong=(size[~found] == 1).sum(),
                 true_multiple=(size[found] > 1).sum())
    for rule, numbers in zip(RULES[3][:8], choices, strict=True):
        stats["includes_"+rule] = numbers.sum()
    return stats


def forecast_scores(counts, sample, n, i):
    a, b, joint = sample.transpose(2, 0, 1)
    observed = np.diff(counts[:, :, 0].reshape(TRIALS, 7, 2), axis=2).squeeze(2)*n
    for method, pred in (("paired", joint*n), ("product", a*b)):
        candidates = (i,) if i < 8 else range(8)
        errors = [np.max(abs(observed-pred[:, k, None]*ON[k]), axis=1) for k in candidates]
        correct = None
        if i < 8:
            # One shared active magnitude, all inactive magnitudes exactly 0.
            correct = (abs(pred[:, i]-JOINT[i]*(n*n//100)) <= n*n//50).sum()
        yield method, np.min(errors, axis=0).sum(), correct


def check_holdout(row, i, j, n, control):
    limits = np.full((7, 2, 1), 800, dtype=np.uint16)
    limits[:, 1, 0] = 100*(8+PROFILES[i])
    pairs = []
    for u in batches(row["seed"], 14, n):
        hit = u.reshape(32, 7, 2, n) < limits
        full = hit.sum(3)
        kept = full-hit[:, :, :, -(3*n//100):].sum(3)
        pairs.append(np.stack([full, kept], 3).reshape(32, 14, 2))
    counts = np.concatenate(pairs)
    check(sha256(counts.astype("<u2").tobytes()).hexdigest() == row["digest"], row["seed"])
    np.testing.assert_array_equal(counts.sum(0), row["totals"])
    analyses = {(r["regime"], r["mode"]): r for r in row["analyses"]}
    check(len(row["analyses"]) == len(analyses) == 10, row["seed"])
    total = 0
    for z, regime in enumerate(("clean", "shared")):
        sample = control[z, j].astype(np.int64)
        for mode in ("paired", "marginal", "drift2", "drift5", "loss3"):
            actual = analyses[regime, mode]
            events = counterfactuals(counts, sample, n, 56*2**j, mode, i)
            if mode == "paired":
                for method, error, accurate in forecast_scores(counts, sample, n, i):
                    check(actual[method+"_error_sum"] == error, (row["seed"], method))
                    if accurate is not None:
                        events[method+"_accurate"] = accurate
            check(events == actual["events"], (row["seed"], regime, mode, events))
            total += len(events)
    return total


def audit_series(job):
    stage, i, j, row = job
    n = (800 if stage in (0, 3) else 400)*4**j
    control = np.memmap(ROOT/"control-counts.bin", dtype="<u2", mode="r", shape=(2, 3, TRIALS, 8, 3))
    if stage == 0:
        np.testing.assert_array_equal(calibration(i, j, n), control[i, j])
        return 0
    check(row["n"] == n and row["seed"] == [106650, stage, i, j], row["seed"])
    if stage == 3:
        return check_holdout(row, i, j, n, control)
    return check_tasks(row, stage, i, n)


def verify_populations():
    with (ROOT/"cells.csv").open() as f:
        cells = list(csv.DictReader(f))
    for stage in (1, 2):
        for i, rule in enumerate(RULES[stage]):
            rows = [r for r in cells if int(r["question"]) == stage and r["rule"] == rule]
            for arm, row in zip(final_arms(stage, i), rows, strict=True):
                law = [Fraction(row[key])*10000 for key in ("target", "other", "remaining")]
                check(list(arm) == law, (stage, rule))
    with (ROOT/"population.csv").open() as f:
        for r, profile in zip(csv.DictReader(f), PROFILES, strict=True):
            check([int(r[f"cell{k}"]) for k in range(1, 8)] == list(profile), r["rule"])
            # Enumerate common frequencies on the integer point grid. Each
            # nonempty mask fixes its only possible value at an integer here.
            match = ""
            for k, rule in enumerate(RULES[3][:8]):
                if any(np.array_equal(theta*ON[k], profile) for theta in range(31)):
                    match += rule
                distance = max(abs(profile-EXPECTED[k]))
                check(int(r["min_"+rule]) == distance, (r["rule"], rule))
            check(match == r["marginal"], r["rule"])


def main():
    verify_populations()
    data = [json.loads(line) for line in (ROOT/"counts.jsonl").read_text().splitlines()]
    records = {(r["stage"], r["rule"], r["n"]): r for r in data}
    check(len(data) == len(records) == 78, "draws")
    jobs = [(s, i, j, records.get((s, rule, (800 if s == 3 else 400)*4**j)))
            for s, rules in enumerate(RULES) for (i, rule), j in product(enumerate(rules), range(3))]
    with ProcessPoolExecutor(max_workers=4) as pool:
        events = sum(pool.map(audit_series, jobs))
    check(events == 5133, "event total")
    print(f"Verified 252 final laws, 12 profiles, {len(jobs)} streams, 36 digests and {events} event counts")


if __name__ == "__main__":
    main()

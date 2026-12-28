"""Second construction from the plan. No imports from the study implementation."""

import csv
from fractions import Fraction as F
from itertools import product
import json
from math import lcm
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent
ORDER = tuple("".join(h) for h in product("TOB", repeat=3))


def reconstruct(rule, uptake, audience, time, record, price, arm):
    """Direct joint mass by initial and provisional answer, then two transitions."""
    base = {"T": F(35, 100), "O": F(35, 100), "B": F(30, 100)}
    shift = F(uptake, 100) if rule != "N" and arm == "VS" else F()
    fresh = F(2 if time == "now" else 4, 10)
    returned = rule == "E" and audience == "gone"
    correction = F(4, 5) if record == "strong" else F()
    ordinary = F(3, 20) if price == "paid" else F(3, 5)
    joint = dict.fromkeys(ORDER, F())
    for x in "TOB":
        mass = base[x] - (shift if x == "O" else 0)
        special = shift if x == "T" else F()
        # Refresh contributes to all ordinary columns. An erased commitment
        # without a fresh draw contributes only to the alternative column.
        row = {y: (mass+special)*fresh*base[y] for y in "TOB"}
        row[x] += mass*(1-fresh)
        moved = special*(1-fresh)
        if returned:
            row["O"] += moved
            moved = F()
        reverse = correction/4 if rule in "MD" else correction
        costly = F(1, 2) if rule in "LMD" and price == "paid" else ordinary
        changed = row["T"]*correction + moved*reverse
        t = row["T"]*(1-correction) + moved*(1-reverse)
        o = row["O"] + changed/4
        joint[x+"TT"] = row["T"]*(1-correction)*ordinary + moved*(1-reverse)*costly
        joint[x+"TB"] = t-joint[x+"TT"]
        joint[x+"OO"] = o*ordinary
        joint[x+"OB"] = o*(1-ordinary)
        joint[x+"BB"] = row["B"]+3*changed/4
    return list(joint.values())


def verify_laws():
    seen = set()
    with (ROOT/"histories.csv").open() as f:
        for row in csv.DictReader(f):
            key = tuple(row[k] for k in ("rule", "uptake_pct", "audience", "time",
                                         "record", "price", "arm"))
            probs = reconstruct(key[0], int(key[1]), *key[2:])
            if key in seen or probs != [F(row[h]) for h in ORDER]:
                raise ValueError(f"history mismatch {key}")
            seen.add(key)
    if len(seen) != 384:
        raise ValueError("incomplete law archive")
    return len(seen)


def independently_score(hist, n):
    """Use direct proportions, variances and explicit history columns."""
    x = {key: hist[:, :, i]/n for i, key in enumerate(ORDER)}
    target = x["TTT"]+x["OTT"]+x["BTT"]
    other = x["TOO"]+x["OOO"]+x["BOO"]
    second = target+x["TTB"]+x["OTB"]+x["BTB"]

    def estimate(p, start=0):
        a, b = p[:, start], p[:, start+1]
        return b-a, (b*(1-b)+a*(1-a))/n

    def call(pair):
        d, var = pair
        return (var > 0) & (d > 1.96*np.sqrt(var))

    d0, v0 = estimate(target)
    d1, v1 = estimate(target, 2)
    tests = dict(persistence=call(estimate(second)), linked=call(estimate(x["TTT"]+x["TTB"])),
                 action=call((d0, v0)), triple=call(estimate(x["TTT"])),
                 any_action=call(estimate(target+other)), residual=call((d1, v1)),
                 resistance=call((d1-.5*d0, v1+.25*v0)), strong_y=call(estimate(second, 2)))
    tests["simple"] = tests["persistence"] & tests["action"] & tests["residual"]
    tests["strict"] = tests["simple"] & tests["resistance"]
    return {k: int(v.sum()) for k, v in tests.items()}


def replay_selected():
    # Post-run validation, not a new prediction. Replay complete streams
    # covering each budget and both strengths.
    records = [json.loads(s) for s in (ROOT/"counts.jsonl").read_text().splitlines()]
    for i, j in ((1, 1), (2, 0), (3, 3), (4, 2), (5, 4)):
        rule = "NEFLMD"[i]
        budget = (400, 1600, 4800, 12800, 4800)[j]
        uptake = 5 if j == 4 else 10
        n = budget//4
        probs = [reconstruct(rule, uptake, "gone", "delay", record, "paid", arm)
                 for record in ("neutral", "strong") for arm in ("VH", "VS")]
        den = lcm(*(x.denominator for p in probs for x in p))
        cdf = [np.cumsum([int(x*den) for x in p]) for p in probs]
        rng = np.random.default_rng([106630, i, j])
        hist = np.zeros((16384, 4, 27), dtype=np.int64)
        for start in range(0, 16384, 256):
            u = rng.integers(den, size=(256, 4, n), dtype=np.uint32)
            for k in range(4):
                labels = np.searchsorted(cdf[k], u[:, k], side="right")
                hist[start:start+256, k] = [np.bincount(row, minlength=27) for row in labels]
        row = records[5*i+j]
        if (row["scale"] != den or row["histories"] != hist.sum(axis=0).tolist()
                or row["events"] != independently_score(hist, n)):
            raise ValueError(f"reconstruction differs for {rule} {budget} {uptake}")
        print(f"Verified ten event counts and all history totals for {rule} {budget} +{uptake}")


if __name__ == "__main__":
    print("Independently verified laws", verify_laws())
    replay_selected()

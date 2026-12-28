"""Independent post-run reconstruction from the registration. No simulator imports."""

import csv
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np

from .portability import reference

ROOT = Path(__file__).parent
RULES = "IAHGDPWN"
STRESS = "base half zero mix outage source one three unequal joint".split()
REPS = 4096


def check(ok, item):
    if not ok:
        raise ValueError(f"independent check failed for {item}")


def design(label, stage):
    # Construct target gains directly in basis points. The remaining binary
    # outcome mass splits into explicit abstentions and other names.
    probs = []
    if stage == 3:
        gain = {"zero": 0, "half": 500, "mix": 500}.get(label, 1000)
        probs = [(3500, 3000)]*3+[(3500+gain, 3000)]
    else:
        strong_j = {
            "A": (800, 200, 800, 160), "G": (800, 350, 800, 280),
            "D": (800, 800, 200, 160), "N": (200, 200, 200, 160),
            "zero": (200, 200), "mix": (800, 500), "half": (500, 500),
        }.get(label, (800, 800, 800, 640))
        for index in range(4 if stage == 1 else 2):
            load = index == 3
            weak = label == "W" and index != 2
            nt = 100 if weak else 400 if load else 800
            gains = [(nt, nt//(2 if label == "P" else 5)), (800 if load else 1000, strong_j[index])]
            if stage == 1:
                nr = 400 if load else 600
                gains.insert(0, (nr, nr//(2 if label == "P" else 5)))
            for neutral, strong in gains:
                probs += [(3500, 3000), (3500+neutral, 3000), (700, 5100),
                          (700+strong, 5100+Q(3,4)*(neutral-strong))]
    masses = np.array([[int(Q(x)*100) for x in pair] for pair in probs], dtype=int)
    if label in ("joint", "outage"):
        masses[1::2] -= (masses[1::2]-masses[::2])//4
    return masses


def diagnostics(label):
    return [625 if label == "G" else 500, 600 if label == "W" else 900,
            {"D": 550, "W": 450}.get(label, 750)]


def replay(stage, label, seed, h):
    rng = np.random.default_rng(seed)
    results = []
    for k, (target, abstain) in enumerate(design(label, stage)):
        miss = {"one": .01, "three": .03}.get(label, 0.)
        if label in ("joint", "unequal"):
            miss = (.01, .03)[k%2]
        if label in ("source", "joint"):
            positive = rng.binomial(h//16, .5, REPS)*16
            groups = [(positive, target+30000), (h-positive, target-30000)]
        else:
            groups = [(h, target)]
        chosen, withheld, absent = np.zeros((3, REPS), dtype=int)
        for size, t in groups:
            skip = rng.binomial(size, miss, REPS)
            hit = rng.binomial(size-skip, t/1000000, REPS)
            withheld += rng.binomial(size-skip-hit, abstain/(1000000-t), REPS)
            absent += skip
            chosen += hit
        results.append([chosen, h-chosen-withheld-absent, withheld, absent])
    probes = np.empty((REPS, 0), dtype=int)
    if stage == 1:
        probes = np.array([rng.binomial(h, p/1000, REPS) for p in diagnostics(label)]).T
    return np.array(results).transpose(2, 0, 1), probes


def fit_events(outcomes, answers, h, rule):
    data = np.column_stack((outcomes[:, :, 0], answers))
    bound = {400: 40, 1600: 80, 6400: 160}[h]*1000000
    fits = []
    for r in RULES:
        expected = np.r_[design(r, 1)[:, 0], np.array(diagnostics(r))*1000]
        fits.append((abs(data*1000000-expected*h).max(1) <= bound))
    count = np.sum(fits, axis=0)
    truth = fits[RULES.index(rule)]
    return dict(empty=count == 0, multiple=count > 1, correct=truth & (count == 1),
                wrong=~truth & (count == 1), pair=fits[0] & fits[2] & (count == 2))


def compare(outcomes, answers, stage, rule, h):
    # Use proportions and direct standard errors. Retain count comparisons
    # for the strict neutral gate. Evaluate all 16 corners simultaneously.
    lower = outcomes[:, :, 0].T
    upper = lower+outcomes[:, :, 3].T
    p = np.median(np.stack([lower, upper, np.full_like(lower, h//2)]), axis=0)/h
    v = (p*(1-p)+(15*.03**2 if rule in ("joint", "source") else 0))/h
    var = v[::2]+v[1::2]
    low = lower[1::2]-upper[::2]
    high = upper[1::2]-lower[::2]
    x, y = low/h, high/h
    estimates, calls = {}, {}

    def record(name, lo, hi, variance):
        width = 1.96*np.sqrt(variance)
        estimates[name] = (lo.mean(), hi.mean(), width.mean())
        return (variance > 0) & (lo > width)

    if stage == 3:
        calls["audience"] = record("audience", x[1]-y[0], y[1]-x[0], var.sum(0))
        return calls, estimates
    panels = {}
    for idx, key in enumerate("ELOF" if stage == 1 else "EL"):
        k = (idx+1)*(6 if stage == 1 else 4)-4
        use = [k+3, k, k+1, k+2]
        end = [(x[t], y[t]) for t in use]
        points = [a*b-c*d for a,b,c,d in product(*end)]
        left, right = np.min(points, axis=0), np.max(points, axis=0)
        maximum = np.maximum(abs(x[use]), abs(y[use]))
        variance = (maximum[[1,0,3,2]]**2*var[use]).sum(0)
        check_neutral = [k, k+2]
        gate = ((low[check_neutral] > h//50) & (var[check_neutral] > 0)
                & (1.96*np.sqrt(var[check_neutral]) <= .04)).all(0)
        panels[key] = (left, right, variance, gate)
        raw = record(key, left, right, variance)
        calls.update({key+"_weak": ~gate, key+"_raw": raw, key+"_positive": raw & gate})
    for key in (("EL", "OL", "LF") if stage == 1 else ["EL"]):
        a,b,s,e = panels[key[0]]
        c,d,t,f = panels[key[1]]
        calls[key] = record(key, a-d, b-c, s+t) & e & f
    if stage == 1:
        for key, k in (("JR", 11), ("TR", 9)):
            diff = x[k]-x[7]
            calls[key] = record(key, diff, diff, var[k]+var[7])
        a,b,c = answers.T/h
        calls["leak"] = record("leak", a-.5, a-.5, a*(1-a)/h)
        calls["recall"] = record("recall", b-c, b-c, (b*(1-b)+c*(1-c))/h)
        calls.update(fit_events(outcomes, answers, h, rule))
    return calls, estimates

def main():
    with (ROOT/"cells.csv").open() as f:
        cells = list(csv.DictReader(f))
    for row, (r, k) in zip(cells, product(RULES, range(48)), strict=True):
        t, a = design(r, 1)[k]
        values = [Q(row[x])*1000000 for x in ("target", "other", "insufficient")]
        check(row["rule"] == r and values == [t, 1000000-t-a, a], (r,k))
    jobs = [(s,i,j,label) for s,labels in enumerate((RULES,STRESS,STRESS),1)
            for i,label in enumerate(labels) for j in range(3)]
    records = [json.loads(line) for line in reference("counts.jsonl").read_text().splitlines()]
    events = summaries = 0
    for row, (stage, i, j, label) in zip(records, jobs, strict=True):
        h = 400*4**j*(4 if stage == 3 else 1)
        seed = [106660, stage, i, j]
        check(row["seed"] == seed and row["label"] == label and row["h"] == h, seed)
        obs, probes = replay(stage, label, seed, h)
        check((obs.shape[1]+probes.shape[1])*h == row["total"], (seed, "total"))
        np.testing.assert_array_equal(obs.sum(0), row["totals"])
        np.testing.assert_array_equal(probes.sum(0), row["probes"])
        digest = sha256(obs.astype("<u2").tobytes())
        digest.update(probes.astype("<u2").tobytes())
        check(digest.hexdigest() == row["digest"], (seed, "digest"))
        calls, stats = compare(obs, probes, stage, label, h)
        check(set(calls) == set(row["events"]) and set(stats) == set(row["estimates"]), seed)
        for key, mask in calls.items():
            count = int(mask.sum())
            check(count == row["events"][key], (seed, key, count, row["events"][key]))
        for key, values in stats.items():
            stored = row["estimates"][key]
            np.testing.assert_allclose(values, [stored[f] for f in ("lower","upper","half_width")],
                                       rtol=0, atol=1e-12)
        events += len(calls)
        summaries += len(stats)
    check((len(cells),len(records),events,summaries) == (384,84,816,384), "totals")
    print("Rebuilt 384 laws and 84 streams. Verified 816 event counts and 384 contrast summaries.")


if __name__ == "__main__":
    main()

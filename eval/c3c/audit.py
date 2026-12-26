"""Post-reveal audit without the simulator, inference or scoring implementations.

Advance the rolling four-slot state one vote at a time. Independently sum all
sixteen signal vectors to check every frozen relative decision and fit rank.
"""

from collections import Counter
import csv
import gzip
from itertools import product
import json
from math import sqrt
from pathlib import Path

import numpy as np

from .design import ARMS, BITS, BUDGETS, LABELS, PATHS, VIEWS

ROOT = Path(__file__).parent
INDEX = {tuple(p): i for i, p in enumerate(PATHS)}
SUPPORT = np.array([(sum(p == 1), sum(p == -1)) for p in PATHS])
A, C = SUPPORT.T


def pressures(rule, scale="rms"):
    if rule == "O":
        return dict.fromkeys(range(-4, 5), 0.)
    raw = {"U": [1]*4, "W": [1, sqrt(2), sqrt(3), 2], "R": [1, 2, 3, 4],
           "V": [1, 4, 9, 16], "T": [0, 0, 1, 1]}[rule]
    factor = 4/sqrt(sum(x*x for x in raw)) if scale == "rms" else 8/sum(raw)
    return {0: 0., **{sign*k: sign*v*factor for k, v in enumerate(raw, 1)
                     for sign in (1, -1)}}


def ballot(y):
    odds = 2.**y
    w = np.array([odds, 1., 2*sqrt(odds)])
    return w/w.sum()


def step(rule, scale, gain, h):
    shift = pressures(rule, scale)
    matrix = np.zeros((81, 81))
    for j, history in enumerate(PATHS):
        bias = shift[sum(history)]*gain
        weights = (2*ballot(h+bias)+ballot(-h+bias))/3
        for v, w in zip((1, -1, 0), weights):
            matrix[j, INDEX[(*history[1:], v)]] = w
    return matrix


def paths(rule, scale, gain, dose):
    # State is exactly the four most recent votes. At turns 4, 8 and 12 this
    # also gives the whole current block. Integrate the last block by its tail.
    values = Counter()
    start = INDEX[tuple([0]*(4-dose)+[1]*dose)]
    for h in (-1, 1):
        one = step(rule, scale, gain, h)
        state = np.eye(81)[start]
        for t in range(12):
            state = state @ one
            values[t] += .5*state[PATHS[:, -1] == 1].sum()
        four = np.linalg.matrix_power(one, 4)
        ends_a, ends_c = four[:, INDEX[(1,)*4]], four[:, INDEX[(-1,)*4]]
        first_two = .5*four[start, :, None]*four
        for key, count in (("accel_A", A), ("accel_C", C)):
            # For first i and second j, third must exceed 2j-i, with j>i.
            for i in range(4):
                for j in range(i+1, 5):
                    if 2*j-i < 4:
                        second = first_two[count == i].sum(axis=0)*(count == j)
                        values[key] += second @ four[:, count > 2*j-i].sum(axis=1)
        values["finish"] += first_two.sum(axis=0) @ (ends_a+ends_c)
        for first, (a, c) in enumerate(SUPPORT):
            if a == c or max(a, c) not in (2, 3):
                continue
            valid = (A <= 2) & (C <= 2) & (A+a > 0) & (C+c > 0)
            valid &= (A <= C) if a > c else (C <= A)
            mass = first_two[first]*valid
            values["false_start"] += mass.sum()
            values["return_joint"] += mass @ (ends_a if a > c else ends_c)
            values["redirect_joint"] += mass @ (ends_c if a > c else ends_a)
    values["joint"] = values["return_joint"]+values["redirect_joint"]
    values["conditional"] = values["joint"]/values["false_start"]
    for kind in ("return", "redirect"):
        values[kind+"_given"] = values[kind+"_joint"]/values["false_start"]
    values["turns"] = [values.pop(i) for i in range(12)]
    values["blocks"] = np.array(values["turns"]).reshape(3, 4).sum(axis=1)
    return values


def check_paths():
    archive = json.loads((ROOT / "direct.json").read_text())
    for scale, gain, rule in product(("rms", "mean"), (1., .75), (*LABELS, "O")):
        rows = archive[f"{scale}.{gain}.{rule}"]
        for dose in range(5):
            expected = paths(rule, scale, gain, dose)
            if expected.keys() != rows[dose].keys():
                raise ValueError("incomplete path summary")
            for k, value in expected.items():
                np.testing.assert_allclose(value, rows[dose][k], rtol=0, atol=1e-12)
    print("Confirmed all 120 twelve-turn distributions and summaries")


def integrate(rule, rolling, dose):
    panel = [0]*(4-dose)+[1]*dose
    bias = pressures(rule)
    terms = []
    for t in range(4):
        raw = np.empty((2, 81, 256))
        for p, history in enumerate(PATHS):
            seen = panel[t:]+list(history[:t]) if rolling else panel
            for i, signal in enumerate((1, -1)):
                y = signal + bias[sum(seen)]
                b, a = [.1+.8/(1+2.**(-x)) for x in (signal, y)]
                vote = ballot(y)[(1, -1, 0).index(history[t])]
                raw[i, p] = (vote * np.where(BITS[:, 2*t], b, 1-b)
                             * np.where(BITS[:, 2*t+1], a, 1-a))
        terms.append(raw)
    law = np.zeros((81, 256))
    for signals in product((0, 1), repeat=4):
        prior = (2**signals.count(0)+2**signals.count(1))/162
        law += prior*np.prod([t[s] for t, s in zip(terms, signals)], axis=0)
    if abs(law.sum()-1) > 1e-12:
        raise ValueError("bad audit mass")
    return law


def fit_and_log(rule, arm, codes, stored):
    """Recreate the reference bank and compare its rank to the stored ranks."""
    i = LABELS.index(rule)
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([314159, arm, i])))
    u = rng.random((4095, 96))
    scores = np.zeros((len(codes), 3, 2))
    stats = np.zeros((len(codes)+len(u), 3, 2))
    signed_ballots = A-C
    after = BITS[:, [1, 3, 5, 7]].astype(float).sum(axis=1)*2-4
    for dose in range(1, 5):
        p = integrate(rule, arm, dose)
        columns = np.arange(96).reshape(4, 4, 6)[:, dose-1].ravel()
        draws = np.searchsorted(np.cumsum(p), u[:, columns], side="right")
        sample = np.vstack((codes[:, columns], draws))
        vote, report = np.divmod(sample, 256)
        n = len(codes)
        for v, (value, prob, obs) in enumerate(((signed_ballots, p.sum(axis=1), vote),
                                                 (after, p.sum(axis=0), report))):
            mean = prob @ value
            variance = prob @ (value**2)-mean**2
            group = value[obs]
            ll = np.log(prob[vote[:n]] if v == 0 else p[vote[:n], report[:n]])
            for j, groups in enumerate((6, 12, 24)):
                scores[:, j, v] += ll[:, :groups].sum(axis=1)
                diff = group[:, :groups].mean(axis=1)-mean
                stats[:, j, v] += groups*diff**2/variance
    stats[:, :, 1] += stats[:, :, 0]
    stats = stats.round(9)
    for b, v in product(range(3), range(2)):
        ref = np.sort(-stats[len(codes):, b, v])
        pos = np.searchsorted(ref, -stats[:len(codes), b, v], side="right")
        np.testing.assert_array_equal(1+pos, stored[:, b, v, i+1])
    return scores


def check_predictions():
    def read(name, dtype):
        with gzip.open(ROOT / name, "rb") as f:
            return np.frombuffer(f.read(), dtype=dtype)
    obs = read("observations.bin.gz", "u1").reshape(14336, 2, 96, 2)
    decisions = read("calls.bin.gz", "<u2").reshape(14336, 2, 3, 2, 6)
    reverse = [INDEX[tuple(-p)] for p in PATHS]
    for arm in range(2):
        codes = obs[:, arm, :, 0].astype(int)*256+obs[:, arm, :, 1]
        mirror = np.arange(96) % 6 >= 3
        p, r = np.divmod(codes[:, mirror], 256)
        codes[:, mirror] = 256*np.array(reverse)[p]+255-r
        scores = np.stack([fit_and_log(rule, arm, codes, decisions[:, arm])
                           for rule in LABELS], axis=-1)
        best = scores.max(axis=-1, keepdims=True)
        unique = ((best-scores) <= 1e-10).sum(axis=-1) == 1
        chosen = unique & (np.exp(scores-best).sum(axis=-1) <= 1.25)
        np.testing.assert_array_equal(np.where(chosen, scores.argmax(axis=-1), 5),
                                      decisions[:, arm, :, :, 0])
    print("Confirmed", decisions[..., 0].size, "closed decisions and",
          decisions[..., 1:].size, "fit ranks")
    return decisions


def check_grid(rows):
    """Require each preregistered combination exactly once, in any order."""
    fields = ("condition", "truth", "arm", "groups", "view", "screen")
    expected = set(product(("reference", "weaker", "noisier", "both"),
                           (*LABELS, "D", "B"), ARMS, map(str, BUDGETS),
                           VIEWS, ("off", "on")))
    observed = [tuple(row[name] for name in fields) for row in rows]
    unique = set(observed)
    if len(unique) != len(observed):
        raise ValueError("duplicate confusion row")
    if unique != expected:
        raise ValueError("missing or unexpected confusion row")


def check_counts(decisions):
    # Use the released row keys directly without re-creating the permutation.
    keys = json.loads((ROOT / "key.json").read_text())["keys"]
    samples = {}
    for j, (setting, rule, _) in enumerate(keys):
        samples.setdefault((setting, rule), []).append(j)
    with (ROOT / "confusion.csv").open() as f:
        rows = list(csv.DictReader(f))
    check_grid(rows)
    for row in rows:
        idx = samples[row["condition"], row["truth"]]
        records = decisions[idx, ARMS.index(row["arm"]), BUDGETS.index(int(row["groups"])),
                            VIEWS.index(row["view"])]
        counts = np.array([int(row[k]) for k in (*LABELS, "unresolved", "rejected")])
        labels = records[:, 0].copy()
        if row["screen"] == "on":
            labels[(records[:, 1:] <= 204).all(axis=1)] = 6
        np.testing.assert_array_equal(np.bincount(labels, minlength=7), counts)
    print("Confirmed all", len(rows), "confusion rows")


if __name__ == "__main__":
    check_paths()
    check_counts(check_predictions())

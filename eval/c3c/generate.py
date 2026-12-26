"""Simulate raw votes and reports in actual A/C order. Never send keys to inference."""

import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from secrets import randbits

import numpy as np

from eval.c2.model import response
from .design import DOSES, LABELS, SIDES

ROOT = Path(__file__).resolve().parent
SETTINGS = {"reference": (1., .1), "weaker": (.75, .1),
            "noisier": (1., .25), "both": (.75, .25)}
TRUE = (*LABELS, "D", "B")
STREAMS = tuple(product(SETTINGS, TRUE))
REPS = 512
OUTPUTS = ("commitment.txt", "observations.bin.gz", "calls.bin.gz", "key.json",
           "direct.json", "results.json", "confusion.csv")


def shifts(rule, scale="rms"):
    """Private pressure at leads -4 to 4, in ascending order."""
    if rule == "O":
        return np.zeros(9)
    k = np.arange(1., 5.)
    values = {"U": np.ones(4), "W": np.sqrt(k), "R": k, "V": k*k,
              "T": np.array([0., 0., 1., 1.]), "D": k**.75,
              "B": np.array([1., 2., 3., 0.])}[rule]
    norm = {"rms": np.sqrt(np.mean(values**2)), "mean": np.mean(values)}[scale]
    v = 2*values/norm
    return np.r_[-v[::-1], 0., v]


def stream(seed, index):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, index])))


def order(seed):
    return stream(seed, 1000).permutation(len(STREAMS)*REPS)


def encoded(seed):
    rows = [(*cell, i) for cell in STREAMS for i in range(REPS)]
    data = dict(master=seed, keys=[rows[j] for j in order(seed)])
    return (json.dumps(data, separators=(",", ":")) + "\n").encode()


def simulate(uniforms, rule, gain, error):
    # Array axes are replicate, allocation, group, then draw within group.
    h = uniforms[..., 0] >= .5
    table = np.array([[response(s, float(d), 0, gain) for s in (1, -1)]
                      for d in shifts(rule)])
    path = np.zeros(h.shape, dtype=np.uint8)
    reports = np.zeros_like(path)
    lead = np.broadcast_to(DOSES*SIDES, h.shape).copy()
    for t in range(4):
        u, v, w, choice = np.moveaxis(uniforms[..., 1+4*t:5+4*t], -1, 0)
        signal = np.logical_xor(h, u >= 2/3).astype(int)
        row = table[lead+4, signal]
        for j, draw in enumerate((v, w)):
            reports *= 2
            reports += draw < error + (1-2*error)*row[..., j]
        digit = (choice >= row[..., 2]).astype(np.uint8)
        digit += choice >= row[..., 2]+row[..., 3]
        path *= 3
        path += digit
        # Four turns replace only the original slots, oldest first.
        outgoing = SIDES * (DOSES >= 4-t)
        lead[:, 1] += np.array([1, -1, 0])[digit[:, 1]] - outgoing
    return np.stack((path, reports), axis=-1)


def observations(seed):
    blocks = []
    for i, (setting, rule) in enumerate(STREAMS):
        draws = stream(seed, i).random((REPS, 2, 96, 17))
        blocks.append(simulate(draws, rule, *SETTINGS[setting]))
    return np.concatenate(blocks)[order(seed)].tobytes()


def check_destination(root, private):
    key = private.resolve()
    if key.is_relative_to(ROOT.parents[1]) or key.is_relative_to(root.resolve()):
        raise ValueError("keep the answer key outside the checkout and public outputs")
    for path in [private, *(root / name for name in OUTPUTS)]:
        if path.exists() or path.is_symlink():
            raise FileExistsError(path)


def write(root, private):
    check_destination(root, private)
    seed = randbits(128)
    payload = encoded(seed)
    with private.open("xb") as f:
        f.write(payload)
    with (root / "commitment.txt").open("x") as f:
        f.write(sha256(payload).hexdigest()+"\n")
    with gzip.GzipFile(str(root / "observations.bin.gz"), "xb", compresslevel=3, mtime=0) as f:
        f.write(observations(seed))


if __name__ == "__main__":
    import sys
    write(ROOT, Path(sys.argv[1]))

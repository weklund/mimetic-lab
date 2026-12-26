"""Fresh masked groups using C2 and C3 policies, with the answer key kept separately."""

from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import product
import json
from math import copysign, sqrt
from pathlib import Path
from secrets import randbits

import numpy as np

from eval.c2.model import response
from eval.c3.design import GRAPHS, START
from eval.c3.generate import rows as earlier_rows
from .design import ALL, LABELS, SCHEDULE

TRUTHS = LABELS + ("W",)
SETTINGS = {"reference": (1., .10), "stress": (.75, .25)}
REPS = 384
STREAMS = tuple(product(SETTINGS, GRAPHS, TRUTHS))
ROOT = Path(__file__).resolve().parent


def rows(rule, scene, gain, prefix):
    if rule not in ("R", "W"):
        return earlier_rows(rule, scene, gain, prefix)
    visible = scene.opening + prefix
    lead = visible.count("A") - visible.count("C") + 3*scene.side
    shift = lead if rule == "R" else copysign(sqrt(abs(lead)), lead)
    return [response(s + scene.act, shift, 0, gain) for s in (1, -1)]


def stream(master, index):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([master, index])))


def permutation(master):
    return stream(master, 1000).permutation(len(STREAMS) * REPS)


def key_bytes(master):
    keys = [(*row, i) for row in STREAMS for i in range(REPS)]
    data = dict(master=master, keys=[keys[i] for i in permutation(master)])
    return (json.dumps(data, separators=(",", ":")) + "\n").encode()


@lru_cache(4)
def table(rule, gain, depth):
    return np.array([[rows(rule, w, gain, "".join(prefix))
                     for prefix in product("AC-", repeat=depth)] for w in ALL])


def sample(index, master):
    condition, graph, rule = STREAMS[index]
    gain, error = SETTINGS[condition]
    # One row of draws per group, in registered order. Prefixes use base three.
    draws = stream(master, index).random((REPS, len(SCHEDULE), 17))
    scenes = np.asarray([ALL.index(w) for w in SCHEDULE])
    h = draws[:, :, 0] >= .5
    path = np.zeros(h.shape, dtype=np.uint8)
    bits = np.zeros_like(path)
    for t, start in enumerate(START[graph]):
        u, v, w, choice = draws[:, :, 1+4*t:5+4*t].transpose(2, 0, 1)
        signal = np.logical_xor(h, u >= 2/3).astype(int)
        depth = t - start
        prefix = path % (3**depth)
        values = table(rule, gain, depth)[scenes, prefix, signal]
        for j, draw in enumerate((v, w)):
            bits *= 2
            bits += draw < error + (1-2*error)*values[:, :, j]
        path *= 3
        path += choice >= values[:, :, 2]
        path += choice >= values[:, :, 2] + values[:, :, 3]
    graph_id = np.full((REPS, 1), GRAPHS.index(graph), dtype=np.uint8)
    return np.hstack((graph_id, np.stack((path, bits), axis=-1).reshape(REPS, -1)))


def observations(master):
    raw = np.vstack([sample(i, master) for i in range(len(STREAMS))])
    return raw[permutation(master)].tobytes()


def check_destination(root, private):
    key = private.resolve()
    if key.is_relative_to(ROOT.parents[1]) or key.is_relative_to(root.resolve()):
        raise ValueError("answer key must be outside the checkout and public outputs")
    for name in ("commitment.txt", "observations.bin.gz", "calls.bin.gz", "key.json",
                 "direct.json", "results.json", "confusion.csv", "pairwise.csv"):
        if (root / name).exists() or (root / name).is_symlink():
            raise FileExistsError(name)


def write(root, private):
    check_destination(root, private)
    master = randbits(128)
    payload = key_bytes(master)
    with private.open("xb") as out:
        out.write(payload)
    with (root / "commitment.txt").open("x") as out:
        out.write(sha256(payload).hexdigest() + "\n")
    with gzip.GzipFile(str(root / "observations.bin.gz"), "xb", compresslevel=3, mtime=0) as f:
        f.write(observations(master))


if __name__ == "__main__":
    import sys
    write(ROOT, Path(sys.argv[1]))

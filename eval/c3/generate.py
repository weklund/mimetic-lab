"""Simulate groups from C2. Keep truth and seeds out of the observation stream."""

from dataclasses import asdict
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
from secrets import randbits

from eval.c2.model import World, enumerate_world, response
from .design import ALIGNED, BASE, GRAPHS, LABELS, PROBES, START

GENERATORS = LABELS + ("U",)
CONDITIONS = {"reference": (1, .10), "stress": (.75, .25)}
N = 512


@lru_cache(None)
def rows(rule, scene, gain, prefix):
    if rule == "U":
        visible = scene.opening + prefix
        tally = visible.count("A") - visible.count("C") + 3 * scene.side
        shift = (tally > 0) - (tally < 0)
        return [response(s + scene.act, shift, 0, gain) for s in (1, -1)]
    return nodes(rule, scene, gain)[prefix][1:]


@lru_cache(None)
def nodes(rule, scene, gain):
    # A clique observes its own prefix. C2 marginalizes hidden signals conditional on H.
    w = World(**asdict(scene))
    return enumerate_world(rule, "local", w, gain, "sequential")["nodes"]


def group(rng, rule, scene, graph, gain, error):
    h = int(rng.random() >= .5)
    path = reports = ""
    for start in START[graph]:
        signal = h if rng.random() < 2/3 else 1-h
        before, after, a, c, _ = rows(rule, scene, gain, path[start:])[signal]
        for p in (before, after):
            reports += "1" if rng.random() < error + (1-2*error)*p else "0"
        u = rng.random()
        path += "A" if u < a else "C" if u < a+c else "-"
    return path + reports


def calibration(master):
    for i, (rule, side, _) in enumerate(product(LABELS, range(2), range(128))):
        obs = group(Random(master+i), rule, ALIGNED[side], "complete", 1, .1)
        yield f"{rule} {side} {obs[:4]}\n"


def assignment(master):
    keys = list(product(CONDITIONS, GRAPHS, GENERATORS, range(N)))
    order = list(range(len(keys)))
    Random(master+1_000_000).shuffle(order)
    return [(i, *keys[i]) for i in order]


def observations(master, keys):
    for i, condition, graph, rule, _ in keys:
        rng = Random(master + 100000 + i)
        groups = (group(rng, rule, scene, graph, *CONDITIONS[condition])
                  for scene in BASE + BASE + PROBES for _ in range(3))
        yield graph + " " + " ".join(groups) + "\n"


def encoded(master, keys):
    return (json.dumps(dict(master=master, keys=keys), separators=(",", ":")) + "\n").encode()


def check_destination(root, private):
    checkout = Path(__file__).resolve().parents[2]
    key = private.resolve()
    if key.is_relative_to(checkout) or key.is_relative_to(root.resolve()):
        raise ValueError("keep the answer key outside the checkout and public data directory")
    for name in ("commitment.txt", "calibration.txt", "observations.txt.gz", "fit.json",
                 "predictions.txt", "key.json", "confusion.csv", "results.json"):
        path = root / name
        if path.exists() or path.is_symlink():
            raise FileExistsError(f"refusing to replace existing experiment file {path}")


def write(root, private):
    check_destination(root, private)
    master = randbits(128)
    keys = assignment(master)
    data = encoded(master, keys)
    with private.open("xb") as f:
        f.write(data)
    with (root / "commitment.txt").open("x") as f:
        f.write(sha256(data).hexdigest()+"\n")
    with (root / "calibration.txt").open("x") as f:
        f.writelines(calibration(master))
    with gzip.GzipFile(filename=str(root / "observations.txt.gz"), mode="xb", mtime=0) as f:
        for line in observations(master, keys):
            f.write(line.encode())


if __name__ == "__main__":
    import sys
    write(Path(__file__).parent, Path(sys.argv[1]))

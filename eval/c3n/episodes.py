"""Post-registration check of continuity from the first early hit to tick 109."""

import argparse
import hashlib
import json

import numpy as np

from .model import ARMS, BLOCKS, HERE, ROUTES, RULES, inputs, simulate


def classify(roster):
    """Rows are ticks 1 to 240. Codes 0, 1 and 2 denote alternative, original and neither."""
    sides = np.where(roster == -12, 0, np.where(roster == 12, 1, 2))

    def first(start, end):
        window = sides[start-1:end]
        k = np.argmax(window != 2, axis=0)
        return k+start, window[k, np.arange(window.shape[1])]

    tick, early = first(36, 47)
    _, late = first(109, 120)
    # An uninterrupted run necessarily already holds at the start of L.
    same = (early == late) & (early != 2)
    time = np.arange(36, 110)[:, None]
    unbroken = same & np.all((time < tick) | (sides[35:109] == early), axis=0)
    joint = np.bincount(early*3+late, minlength=9).reshape(3, 3)
    return joint, np.bincount(early[unbroken], minlength=2)


def episodes(rule):
    cells = json.loads((HERE/f"{rule}.json").read_text())["cells"]
    keys = [(route, arm) for route in ROUTES for arm in ARMS]
    hashes = {k: hashlib.sha256() for k in keys}
    counts = {k: np.zeros((3, 3), dtype="i8") for k in keys}
    runs = {k: np.zeros(2, dtype="i8") for k in keys}
    for block in range(BLOCKS):
        args = inputs(rule, block)
        for k in keys:
            tape = simulate(rule, *k, *args)
            hashes[k].update(tape[10:].T.tobytes())
            pairs = tape.reshape(-1, 2, tape.shape[1]).sum(axis=1, dtype="i1")
            prefix = pairs.cumsum(axis=0, dtype="i2")
            joint, kept = classify(prefix[6:]-prefix[:-6])
            counts[k] += joint
            runs[k] += kept
    data = {}
    for route, arm in keys:
        k = route, arm
        cell = cells[route][arm]
        if hashes[k].hexdigest() != cell["sha256"] or counts[k].tolist() != cell["joint"]:
            raise ValueError(f"Replay mismatch {k}")
        data[route+"/"+arm] = dict(zip("AO", map(int, runs[k]), strict=True))
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE/f"{args.rule}-episodes.json"
    text = json.dumps(episodes(args.rule), indent=2, sort_keys=True)+"\n"
    if args.check:
        if text != path.read_text():
            raise ValueError(f"Stale {path.name}")
    else:
        path.write_text(text)


if __name__ == "__main__":
    main()

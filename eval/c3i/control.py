"""Fixed symmetry fixtures and the bridge to old C3h ballots."""

import argparse
import hashlib
import json

import numpy as np

from eval.c3h import model as previous
from .model import RULES, events, simulate
from .routes import HERE, LOCAL, ROUTES


def swap(data):
    """First row is an odd date (-5 or 1). Swap A and B every other tick."""
    out = data.copy()
    out[::4], out[1::4] = data[1::4], data[::4]
    return out


def symmetry():
    # Fixed draws exercise both groups at early and late dates, without sampling.
    a = np.arange(240*7).reshape(240, 7)
    start = (a[:12].T % 3 - 1).astype(np.int8)
    signals = np.where(a % 5 < 2, -1, 1).astype(np.int8)
    uniform = (a*31 % 101)/101
    for rule in RULES:
        for route in ROUTES:
            other = format(int(route, 2) ^ 9, "04b")
            original = simulate(rule, start, signals, uniform, route)
            flipped = simulate(rule, swap(start.T).T, swap(signals), swap(uniform), other)
            if not np.array_equal(swap(original.T).T, flipped):
                raise ValueError((rule, route, "relabeling"))


def bridge():
    result = {}
    for opening in previous.OPENINGS:
        start, h, signals = previous.inputs(opening)
        for rule in RULES:
            u = previous.draws(opening, rule)
            path = simulate(rule, start, signals, u, LOCAL)
            old = json.loads((HERE.parent/"c3h"/f"{rule}.json").read_text())
            row = old["cells"][opening]["248A"]
            if hashlib.sha256(path[:, 12:].tobytes()).hexdigest() != row["sha256"]:
                raise ValueError("Bridge changed old ballots")
            s = path.cumsum(axis=1, dtype=np.int16)
            same = abs(s[:, 12:]-s[:, :-12]) == 12
            ticks = int(same[:, 1::2].any(axis=1).sum())
            if same.any(axis=1).sum() != row["hit"] or events(path, h, LOCAL)[1]["hit"] != ticks:
                raise ValueError("Clock mismatch")
            result[f"{opening}/{rule}"] = dict(old=row["hit"], paired=ticks, missed=row["hit"]-ticks)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    symmetry()
    table = bridge()
    path = HERE/"clock.json"
    if parser.parse_args().write:
        path.write_text(json.dumps(table, sort_keys=True, indent=2)+"\n")
    elif table != json.loads(path.read_text()):
        raise ValueError("Clock table changed")
    print("Verified 80 route relabelings and all ten C3h ballot hashes")


if __name__ == "__main__":
    main()

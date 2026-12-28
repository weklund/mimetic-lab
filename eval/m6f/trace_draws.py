"""Optional post-run diagnostic. Locate the first diverging binomial draw per stream."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from .laws import TRIALS, UNIT, law, probes, require
from .portability import reference
from .sample import observations


class Trace:
    def __init__(self, seed):
        self.rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed)))
        self.calls = []

    def binomial(self, n, p, size):
        state = self.rng.bit_generator.state
        inputs = np.broadcast_to(n, (size,)).astype("<i8").tobytes()
        draws = self.rng.binomial(n, p, size)
        self.calls.append([state, sha256(inputs).hexdigest(), float(p).hex(),
                           sha256(draws.astype("<i8").tobytes()).hexdigest()])
        return draws


def trace():
    streams = {}
    for line in reference("counts.jsonl").read_text().splitlines():
        row = json.loads(line)
        stage, label, h = row["stage"], row["label"], row["h"]
        rng = Trace(row["seed"])
        cells, loss, shared = law(stage, label)
        counts = observations(rng, cells, loss, h, shared, TRIALS)
        raw = counts.astype("<u2").tobytes()
        if stage == 1:
            answers = np.column_stack([rng.binomial(h, int(p)/UNIT, TRIALS) for p in probes(label)])
            raw += answers.astype("<u2").tobytes()
        require(sha256(raw).hexdigest() == row["digest"], "trace did not reproduce native stream")
        streams[f"{stage}-{label}-{h}"] = rng.calls
    return streams


def compare(left, right):
    require(left.keys() == right.keys(), "stream mismatch")
    differences = {}
    for key, calls in left.items():
        require(len(calls) == len(right[key]), "call count mismatch")
        for i, (x, y) in enumerate(zip(calls, right[key], strict=True), 1):
            require(x[:3] == y[:3], f"state or input divergence at {key} call {i}")
            if x[3] != y[3]:
                differences[key] = i
                break  # Subsequent states and input vectors may depend on the differing draw.
    return differences


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", type=Path)
    mode.add_argument("--compare", nargs=2, type=Path)
    args = parser.parse_args()
    if args.write:
        args.write.write_text(json.dumps(trace())+"\n")
    else:
        print(json.dumps(compare(*(json.loads(p.read_text()) for p in args.compare)), indent=2))

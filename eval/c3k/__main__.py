"""Generate or replay the first spell and first return for a single family."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from eval.c3i.__main__ import compare
from eval.c3i.routes import verify
from .model import (ENVIRONMENTS, HERE, HORIZON, N, OPENINGS, ROUTES, RULES,
                    draws, events, inputs, paths, summarize)
from .score import feasibility, score


def produce(rule, folder):
    feasibility()
    for route in ROUTES:
        verify(route)
    raw = bytearray()
    rows = ["opening,environment,route,lag,still_unanimous,returned_same,returned_other"]
    cells = {}
    for opening in OPENINGS:
        start, a, b, signals = inputs(opening)
        for array in (start, a, b):
            raw.extend(array.tobytes())
        u = draws(opening, rule)
        cells[opening] = {env: {} for env in ENVIRONMENTS}
        for route in ROUTES:
            tapes = paths(rule, start, signals, u, route, a == b)
            for env, tape in tapes.items():
                record = events(tape)
                counts, curve = summarize(record, a, signals[env][0])
                raw.extend(record.tobytes())
                counts["sha256"] = hashlib.sha256(tape[:, 12:].tobytes()).hexdigest()
                cells[opening][env][route] = counts
                for lag, (survival, same, other) in enumerate(curve):
                    rows.append(f"{opening},{env},{route},{lag},{survival},{same},{other}")
    doc = dict(rule=rule, worlds=N, ticks=HORIZON, cells=cells, claims=score(rule, cells))
    (folder/f"{rule}.json").write_text(json.dumps(doc, indent=2, sort_keys=True)+"\n")
    (folder/f"{rule}.csv").write_text("\n".join(rows)+"\n")
    (folder/f"{rule}.bin.gz").write_bytes(gzip.compress(raw, compresslevel=4, mtime=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if args.write:
        produce(args.rule, HERE)
    else:
        with TemporaryDirectory() as folder:
            produce(args.rule, Path(folder))
            compare(args.rule, Path(folder), HERE)
    n = len(OPENINGS)*len(ENVIRONMENTS)*len(ROUTES)*N*2*HORIZON
    print(args.rule, "wrote" if args.write else "replayed", f"{n:,} ballots")


if __name__ == "__main__":
    main()

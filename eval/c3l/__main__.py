"""Generate or replay one family's forced dissent experiment."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from eval.c3i.__main__ import compare
from eval.c3i.routes import verify
from .model import ARMS, HERE, N, ROUTES, RULES, TICKS, events, inputs, outcomes, simulate
from .score import differences, feasibility, score


def produce(rule, folder):
    feasibility()
    signals, uniforms = inputs(rule)
    raw = bytearray()
    rows = ["route,arm,tick,original,alternative,ever_plus,ever_minus,now_plus,now_minus"]
    cells, effects = {}, []
    for route in ROUTES:
        verify(route)
        flags = {}
        cells[route] = {}
        for arm in ARMS:
            tape = simulate(rule, route, arm, signals, uniforms)
            record, curve = events(tape)
            raw.extend(tape[0, 10:12].tobytes())
            raw.extend(record.tobytes())
            flags[arm] = outcomes(record)
            counts = {k: int(v.sum()) for k, v in flags[arm].items()}
            counts["sha256"] = hashlib.sha256(tape[:, 12:].tobytes()).hexdigest()
            cells[route][arm] = counts
            for t, values in enumerate(curve, 1):
                rows.append(f"{route},{arm},{t}," + ",".join(map(str, values)))
        effects.extend(differences(route, flags))
    doc = dict(rule=rule, worlds=N, ticks=TICKS, cells=cells, effects=effects,
               claims=score(rule, effects))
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
    n = len(ARMS)*len(ROUTES)*N*2*TICKS
    print(args.rule, "wrote" if args.write else "replayed", f"{n:,} ballots")


if __name__ == "__main__":
    main()

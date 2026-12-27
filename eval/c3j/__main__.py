"""Generate or exactly replay the archived C3j trials for a response family."""

import argparse
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from eval.c3i.__main__ import compare
from eval.c3i.routes import HERE as PREVIOUS, census
from .model import (ARMS, ENVIRONMENTS, HERE, N, OPENINGS, RULES, TICKS, draws,
                    evidence, inputs, measure, paths)
from .score import claims, estimate, feasibility


def produce(rule, folder):
    feasibility()
    if (PREVIOUS/"routes.csv").read_text() != census():
        raise ValueError("C3i exposure census changed")
    raw = bytearray()
    rows = ["opening,environment,route,tick,unanimous,ever_hit,opposing,ever_opposed"]
    cells, effects, strata = {}, {}, {}
    for opening in OPENINGS:
        start, a, b, correct = inputs(opening)
        for array in (start, a, b):
            raw.extend(array.tobytes())
        strata[opening] = {"same": int((a == b).sum()), "different": int((a != b).sum())}
        signals = dict(evidence(a, b, correct))
        u = draws(opening, rule)
        cells[opening] = {env: {} for env in ENVIRONMENTS}
        for route in ARMS:
            tapes = paths(rule, route, start, signals, u, a == b)
            for env, tape in tapes.items():
                record, counts, curve = measure(tape, a, signals[env][0], route)
                raw.extend(record.tobytes())
                cells[opening][env][route] = counts
                for t, (hit, ever, opp, any_opp) in enumerate(curve, 1):
                    rows.append(f"{opening},{env},{route},{t},{hit},{ever},{opp},{any_opp}")
        effects[opening] = estimate(cells[opening])
    report = dict(rule=rule, worlds=N, ticks=TICKS, strata=strata, cells=cells,
                  effects=effects, claims=claims(rule, effects))
    (folder/f"{rule}.json").write_text(json.dumps(report, sort_keys=True, indent=2)+"\n")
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
    n = len(OPENINGS)*len(ENVIRONMENTS)*len(ARMS)*N*2*TICKS
    print(args.rule, "wrote" if args.write else "replayed", f"{n:,} ballots")


if __name__ == "__main__":
    main()

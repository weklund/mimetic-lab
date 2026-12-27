"""Produce or replay a response family, storing events and full ballot hashes."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .model import N, OPENINGS, RULES, cells, draws, events, inputs, simulate
from .routes import HERE, TICKS, census
from .score import claims, estimate, feasibility, minimum


def produce(rule, folder):
    feasibility()
    if (HERE/"routes.csv").read_text() != census():
        raise ValueError("Check route census first")
    raw = bytearray()
    rows = ["opening,route,tick,unanimous,ever_hit,opposing,ever_opposed"]
    totals, effects = {}, {}
    for opening in OPENINGS:
        start, h, signals = inputs(opening)
        raw.extend(start.tobytes())
        u = draws(opening, rule)
        totals[opening] = {}
        for route, response in cells(rule):
            uniform = u if response == rule else draws(opening, "O")
            path = simulate(response, start, signals, uniform, route)
            record, counts, curve = events(path, h, route)
            raw.extend(record.tobytes())
            counts["sha256"] = hashlib.sha256(path[:, 12:].tobytes()).hexdigest()
            totals[opening][route] = counts
            for t, (hit, ever, opp, any_opp) in enumerate(curve, 1):
                rows.append(f"{opening},{route},{t},{hit},{ever},{opp},{any_opp}")
        effects[opening] = estimate(totals[opening])
    report = dict(rule=rule, worlds=N, ticks=TICKS, cells=totals, effects=effects,
                  claims=claims(rule, effects), lowest_mean=minimum(effects, False),
                  lowest_every=minimum(effects, True))
    (folder/f"{rule}.json").write_text(json.dumps(report, sort_keys=True, indent=2)+"\n")
    (folder/f"{rule}.csv").write_text("\n".join(rows)+"\n")
    (folder/f"{rule}.bin.gz").write_bytes(gzip.compress(raw, compresslevel=4, mtime=0))


def compare(rule, fresh, reference):
    for ext in ("json", "csv", "bin.gz"):
        name = f"{rule}.{ext}"
        a, b = (p.joinpath(name).read_bytes() for p in (fresh, reference))
        if ext == "bin.gz":
            a, b = gzip.decompress(a), gzip.decompress(b)
        if a != b:
            raise ValueError(name)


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
    count = len(list(cells(args.rule)))*len(OPENINGS)*N*TICKS*2
    print(args.rule, "wrote" if args.write else "replayed", f"{count:,} ballots")


if __name__ == "__main__":
    main()

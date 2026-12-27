"""Produce or replay the C3h files for one response family."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from eval.c3e.model import outcomes
from eval.c3f.model import survival_control
from eval.c3g.model import simulate
from .model import N, OPENINGS, PEOPLE, RULES, STEPS, cells, draws, inputs
from .schedule import ALL, HERE, verify
from .score import feasibility, score, summarize


def events(values):
    """One time byte and one flags byte per index. All times include misses."""
    flags = np.zeros(len(values["time"]), dtype="u1")
    for bit, field in enumerate(("alex", "casey", "aligned", "sustained", "terminal")):
        flags |= values[field].astype("u1") << bit
    return np.column_stack((values["time"].astype("u1"), flags)).tobytes()


def survival(rule):
    result = {}
    for r, aligned, value in survival_control():
        if r == rule or (rule == "U" and r == "O"):
            if result.setdefault(f"{r}/{aligned}", value) != value:
                raise ValueError("Survival under sign reversal")
    return {key: round(v, 12) for key, v in result.items()}


def produce(rule, folder):
    verify()
    feasibility()
    effects, totals = {}, {}
    raw = bytearray()
    curves = ["opening,panel,update,unanimous,ever"]
    for opening in OPENINGS:
        start, h, signals = inputs(opening)
        raw.extend(start.tobytes())
        hits = {}
        totals[opening] = {}
        uniforms = draws(opening, rule)
        for panel, response in cells(rule):
            u = uniforms if response == rule else draws(opening, "O")
            tape = simulate(response, start, signals, u, ALL.get(panel))
            digest = hashlib.sha256(tape[:, PEOPLE:].tobytes()).hexdigest()
            values, counts = outcomes(tape, h)
            raw.extend(events(values))
            totals[opening][panel] = dict(sha256=digest,
                **{k: int(v.sum()) for k, v in values.items()})
            hits[panel] = values["hit"]
            curves.extend(f"{opening},{panel},{t},{now},{ever}"
                          for t, (now, ever) in enumerate(counts, 1))
        effects[opening] = summarize(hits)
    result = dict(rule=rule, groups=N, steps=STEPS, cells=totals, effects=effects,
                  claims=score(rule, effects), survival=survival(rule))
    (folder/f"{rule}.json").write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
    for suffix, data in (("bin", raw), ("csv", ("\n".join(curves)+"\n").encode())):
        (folder/f"{rule}.{suffix}.gz").write_bytes(gzip.compress(data, compresslevel=4, mtime=0))


def compare(rule, folder, reference):
    for ext in ("json", "bin.gz", "csv.gz"):
        name = f"{rule}.{ext}"
        def read(base):
            data = (base/name).read_bytes()
            return data if ext == "json" else gzip.decompress(data)
        if read(folder) != read(reference):
            raise ValueError(f"Mismatch in {name}")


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
        with TemporaryDirectory() as work:
            produce(args.rule, Path(work))
            compare(args.rule, Path(work), HERE)
    count = len(list(cells(args.rule)))*N*STEPS*len(OPENINGS)
    print(args.rule, "wrote" if args.write else "replayed", f"{count:,} updates")


if __name__ == "__main__":
    main()

"""Run, validate and replay E2 from the repository root."""

import argparse
from collections import defaultdict
import csv
import gzip
import io
import json
from math import log2
from pathlib import Path
import platform
import tempfile

import networkx as nx
import numpy as np

from .model import ARMS, HORIZON, NONE, SEEDS, SIZES, run
from .score import summarize

ROOT = Path(__file__).parent
ARCHIVE = "trials.jsonl.gz"
SUMMARY = "results.json"
CELLS = "cells.csv"


def series(trial):
    """Inline trial-schema arrays. One unit per active actor, observed before deletion."""
    n = trial["n"]
    out = defaultdict(list)
    for t, state in enumerate(trial["targets"]):
        active = [i for i, x in enumerate(state) if x != NONE]
        counts = [state.count(i) for i in range(n)]
        ranked = sorted(counts, reverse=True)
        total = len(active)
        peak = ranked[0]
        gini = sum((2*i - n + 1)*x for i, x in enumerate(reversed(ranked)))
        share = peak / total if total else 0
        row = dict(t=t, alive_ids=list(range(n)), n_alive=n, system_tension=total,
                   eligible_ids=active, eligible_count=total, top_targets=[state[i] for i in active],
                   received_aggression=counts, modal_agreement=share, top_target_share=share,
                   e2_nonvictim_share=peak / (n - 1),
                   modal_target_id=counts.index(peak) if total else None,
                   aggression_gini=gini/(n*total) if total else 0,
                   aggression_entropy=-sum(x/total*log2(x/total) for x in counts if x),
                   convergence_ratio=peak/ranked[1] if ranked[1] else peak,
                   top_R=peak, mean_R=total/n)
        for name, value in row.items():
            out[name].append(value)
    return dict(out)


def read_archive(base=ROOT):
    with gzip.open(base / ARCHIVE, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def render_cells(summary):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(summary["cells"][0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(summary["cells"])
    return output.getvalue()


def verify(base=ROOT, replay=False):
    def checked():
        for trial in read_archive(base):
            if replay and trial != run(trial["n"], trial["seed"], trial["arm"]):
                raise ValueError("trajectory differs from replay")
            yield trial

    summary = summarize(checked())
    recorded = json.loads((base / SUMMARY).read_text())
    if summary != recorded["results"] or render_cells(summary) != (base / CELLS).read_text():
        raise ValueError("published results differ from the archived votes")
    return summary


def generate(base=ROOT):
    # Stage the whole grid before replacing any published evidence.
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        path = Path(tmp)
        with gzip.GzipFile(filename=str(path / ARCHIVE), mode="wb", mtime=0) as f:
            for n in SIZES:
                for arm in ARMS:
                    for seed in SEEDS:
                        row = run(n, seed, arm)
                        f.write((json.dumps(row, separators=(",", ":")) + "\n").encode())
        summary = summarize(read_archive(path))
        manifest = dict(python=platform.python_version(), numpy=np.__version__,
                        networkx=nx.__version__, horizon=HORIZON, results=summary)
        (path / SUMMARY).write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n")
        (path / CELLS).write_text(render_cells(summary))
        for name in (ARCHIVE, CELLS, SUMMARY):
            (path / name).replace(base / name)
    return summary


def diagnostics(base=ROOT):
    """Exploratory paired timing, conditional on both arms hitting. Never scores L2."""
    verify(base)
    records = {(r["n"], r["arm"], r["seed"]): (r["onset"], r["hit_round"])
               for r in read_archive(base)}
    rows = []
    for n in SIZES:
        full = [records[n, "full", s] for s in SEEDS]
        for arm in ("no_mediation", "linear", "neither", "no_desire_copy"):
            paired = [(t, records[n, arm, s][1]) for s, (_, t) in zip(SEEDS, full)
                      if t is not None and records[n, arm, s][1] is not None]
            rows.append(dict(n=n, arm=arm, full_hostile_round_one=sum(t == 1 for t, _ in full),
                             both_hit=len(paired), full_faster=sum(a < b for a, b in paired),
                             tie=sum(a == b for a, b in paired),
                             full_slower=sum(a > b for a, b in paired)))
    return rows


def participation(base=ROOT):
    """Describe archived triggers without changing the registered outcomes."""
    verify(base)
    for trial in read_archive(base):
        v = trial["trigger_victim"]
        row = trial["targets"][-1]
        result = dict(n=trial["n"], arm=trial["arm"], seed=trial["seed"],
                      victim=v, hit=trial["hit_round"] is not None,
                      abstainers=None, other_targets=None, victim_target=None)
        if v is not None:
            others = [x for i, x in enumerate(row) if i != v]
            result.update(abstainers=others.count(NONE),
                          other_targets=sum(x not in (v, NONE) for x in others),
                          victim_target=row[v])
        if trial["arm"] == "no_desire_copy":
            d = trial["initial"]["desires"]
            result["shared_with_holder"] = any(
                d[h] == obj and d.count(obj) > 1
                for obj, h in enumerate(trial["holders"]))
        yield result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write", action="store_true", help="regenerate all registered trials")
    group.add_argument("--replay", action="store_true", help="also rerun and compare every trial")
    group.add_argument("--diagnostics", action="store_true", help="exploratory timing by pair")
    group.add_argument("--participation", action="store_true", help="audit votes at each trigger")
    group.add_argument("--case", nargs=3, metavar=("N", "ARM", "SEED"))
    opts = parser.parse_args()
    if opts.diagnostics:
        print(json.dumps(diagnostics(), indent=2))
    elif opts.participation:
        print(json.dumps(list(participation()), indent=2))
    elif opts.case:
        n, arm, seed = opts.case
        trial = run(int(n), int(seed), arm)
        trial["series"] = series(trial)
        trial["is_official"] = False
        print(json.dumps(trial, allow_nan=False))
    else:
        summary = generate() if opts.write else verify(replay=opts.replay)
        print(json.dumps(dict(trials=summary["trials"], **summary["l2"]), indent=2))


if __name__ == "__main__":
    main()

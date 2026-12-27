"""Exploratory C3k review checks. Recount existing first returns and benchmark margins."""

import argparse
import gzip
import json

import numpy as np

from .model import ENVIRONMENTS, HERE, MATCHED, N, OPENINGS, ROUTES, RULES
from .score import METRICS

BANDS = ((1, 12), (13, 30), (31, 60), (49, 60))


def timing(record):
    _, first, _, _, _, lag, back = record.T
    results = {}
    for low, high in BANDS:
        valid = (lag >= low) & (lag <= high)
        results[f"{low}-{high}"] = dict(same=int((valid & (first == back)).sum()),
                                         total=int(valid.sum()))
    for label, side in (("same", first), ("other", -first)):
        returned = (back != 0) & (back == side)
        results[label+"_median"] = float(np.median(lag[returned])) if returned.any() else None
    return results


def recount(rule):
    doc = json.loads((HERE/f"{rule}.json").read_text())
    bench = json.loads((HERE/f"{rule}-benchmark.json").read_text())
    times, outcomes, margins = {}, {}, {}
    with gzip.open(HERE/f"{rule}.bin.gz") as stream:
        for opening in OPENINGS[:2]:
            stream.read(14*N)
            shape = (len(ROUTES), len(ENVIRONMENTS), N, 7)
            records = np.frombuffer(stream.read(int(np.prod(shape))), "i1").reshape(shape)
            for i, route in enumerate(ROUTES):
                row = timing(records[i, ENVIRONMENTS.index("opposing")])
                cell = doc["cells"][opening]["opposing"][route]
                for key, field in (("total", "returned"), ("same", "same")):
                    if sum(row[f"{l}-{h}"][key] for l, h in BANDS[:3]) != cell[field]:
                        raise ValueError((rule, opening, route, field))
                times[opening+"/"+route] = row
    for route in ROUTES:
        _, same, other = bench[route]["curve"][60]
        outcomes[route] = dict(same=same, other=other, no_return=1-same-other)
    for key, claim in doc["claims"].items():
        metric = claim["metric"]
        minimum = METRICS[metric][2]
        lower = min(bench[route][metric] for route in MATCHED)
        margins[key] = dict(status=claim["status"], minimum=minimum,
                            smaller_benchmark=lower, margin=lower-minimum)
    return dict(timing=times, per_break=outcomes, comparisons=margins)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    path = HERE/"followups.json"
    body = json.dumps({r: recount(r) for r in RULES}, sort_keys=True, indent=2)+"\n"
    if parser.parse_args().check:
        if path.read_text() != body:
            raise ValueError("Changed C3k follow-ups")
    else:
        path.write_text(body)


if __name__ == "__main__":
    main()

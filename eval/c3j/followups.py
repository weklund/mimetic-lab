"""Three exploratory C3j recounts. Read only the existing paired event archives."""

import argparse
import gzip
import json

import numpy as np

from eval.c3i.routes import LOCAL, MATCHED, ROUTES, components
from .model import ARMS, ENVIRONMENTS, HERE, N, OPENINGS, RULES, TICKS


def count(mask):
    return int(np.count_nonzero(mask))


def summarize(records):
    shared = records[:, ENVIRONMENTS.index("shared")]
    opposing = records[:, ENVIRONMENTS.index("opposing")]
    hit = opposing[:, :, 0] <= TICKS
    base = ARMS.index(LOCAL)
    gains = {r: float(hit[ARMS.index(r)].mean()-hit[base].mean())
             for r in ROUTES if len(components(r)) == 1}
    if len(gains) != 14:
        raise ValueError("Expected fourteen connected routes")
    local_failure = ~hit[base]
    opposed = opposing[base, :, 1] <= TICKS
    per_route = {}
    for route in MATCHED:
        idx = ARMS.index(route)
        contact = hit[idx]
        both = contact & (shared[idx, :, 0] <= TICKS)
        target = shared[idx, :, 5] & 3
        other = opposing[idx, :, 5] & 3
        if not np.array_equal(both, (target != 0) & (other != 0)):
            raise ValueError("Target flags disagree with hits")
        per_route[route] = dict(
            gained=count(contact & local_failure), lost=count(~contact & ~local_failure),
            gained_from_opposed=count(contact & local_failure & opposed),
            both_environments_hit=count(both), changed_target=count(both & (target != other)))
    sums = {k: sum(row[k] for row in per_route.values()) for k in per_route[MATCHED[0]]}
    return dict(connected_gain=gains, worlds=N, local_misses=count(local_failure),
                opposed_misses=count(local_failure & opposed), routes=per_route,
                comparisons=N*len(MATCHED), totals=sums)


def recount(rule):
    original = json.loads((HERE/f"{rule}.json").read_text())
    results = {}
    with gzip.open(HERE/f"{rule}.bin.gz") as stream:
        for opening in OPENINGS[:2]:
            stream.read(14*N)
            shape = (len(ARMS), len(ENVIRONMENTS), N, 6)
            rows = np.frombuffer(stream.read(int(np.prod(shape))), "u1").reshape(shape)
            result = summarize(rows)
            totals = result["totals"]
            net = (totals["gained"]-totals["lost"])/result["comparisons"]
            if abs(net-original["effects"][opening]["opposing.Matched"]["estimate"]) > 1e-12:
                raise ValueError((rule, opening, "net gain"))
            results[opening] = result
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    path = HERE/"followups.json"
    body = json.dumps({r: recount(r) for r in RULES}, sort_keys=True, indent=2)+"\n"
    if parser.parse_args().check:
        if path.read_text() != body:
            raise ValueError("C3j exploratory recount changed")
    else:
        path.write_text(body)


if __name__ == "__main__":
    main()

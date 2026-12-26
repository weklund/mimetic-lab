"""Two post-review comparisons from C2 leaf masses. No scored decisions."""

import gzip
import json
from math import fsum
from pathlib import Path

ROOT = Path(__file__).parent


def followups():
    laws = {}
    with gzip.open(ROOT / "trees.jsonl.gz") as f:
        for row in map(json.loads, f):
            if row["gain"] == 1 and row["schedule"] == "sequential":
                laws[row["world"], row["rule"]] = {
                    p: (a + c) / 2 for p, (a, c) in row["paths"].items()}
    worlds = sorted({key[0] for key in laws})
    rules = sorted({key[1] for key in laws})
    if (len(worlds), len(rules), len(laws)) != (37, 10, 370):
        raise ValueError("incomplete reference grid")

    def rate(world, rule):
        return fsum(p.count("A") * mass / 4 for p, mass in laws[world, rule].items())

    gaps = {}
    for w in worlds:
        m, k = laws[w, "M"], laws[w, "K"]
        distance = fsum(abs(m[p] - k[p]) for p in m) / 2
        gaps[w] = dict(tv=round(distance, 12), M=round(rate(w, "M"), 12),
                       K=round(rate(w, "K"), 12), matched=distance <= 1e-12)

    # Difference between the two exact C1 opening distributions, including silence.
    weights = (21, -3, -18)
    effects = {r: round(100 * fsum(n * rate("open:" + b, r)
                                  for n, b in zip(weights, "AC-")) / 104, 10)
               for r in rules}
    return dict(matched=sum(x["matched"] for x in gaps.values()),
                reference_worlds=gaps, bridge_points=effects)


if __name__ == "__main__":
    print(json.dumps(followups(), indent=2))

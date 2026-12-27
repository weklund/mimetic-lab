"""Three exploratory comparisons from the C3g archives, with no rescoring."""

import argparse
import gzip
import hashlib
import json
from itertools import combinations

import numpy as np

from eval.c3e.audit import unpack
from .audit import DATES, HERE, N, NAMES, RULES

OUT = HERE / "followups.json"


def recover(opening, results):
    raw = gzip.decompress((HERE / f"{opening}.bin.gz").read_bytes())
    if hashlib.sha256(raw).hexdigest() != results["sha256"][opening]:
        raise ValueError("C3g archive mismatch")
    offset = N*12
    start = np.frombuffer(raw, np.int8, offset).reshape(N, 12)
    hits = {}
    for panel in ["O", *DATES]:
        for rule in ("O" if panel == "O" else RULES):
            end = offset + N*48
            path = np.column_stack((start, unpack(raw[offset:end], N)))
            total = path.cumsum(axis=1, dtype=np.int16)
            hit = (np.abs(total[:, 12:] - total[:, :-12]) == 12).any(axis=1)
            key = f"{opening}/{panel}/{rule}"
            if hit.sum() != results["cells"][key]["hit"]:
                raise ValueError(key)
            hits[panel, rule] = hit
            offset = end
    if offset != len(raw):
        raise ValueError("Unexpected archive length")
    return hits


def paired(before, after):
    n = len(before)
    gained = int((after & ~before).sum())
    lost = int((before & ~after).sum())
    return dict(n=n, before=int(before.sum()), after=int(after.sum()),
                gained=gained, lost=lost, changed_pct=100*(gained+lost)/n,
                net_pp=100*(gained-lost)/n)


def scales(before, after):
    a, b = int(before.sum()), int(after.sum())
    return dict(n=len(before), late=a, early=b, gain_pp=100*(b-a)/len(before),
                relative_gain_pct=100*(b-a)/a if a else None)


def matched():
    def signature(ages):
        return sum(ages), len(set(ages) & {j+1 for j in ages})
    return [(a, b) for a, b in combinations(DATES, 2)
            if signature(DATES[a]) == signature(DATES[b])]


def compute():
    results = json.loads((HERE / "results.json").read_text())
    out = {}
    for name in NAMES:
        hits = recover(name, results)
        out[name] = dict(
            both_earlier={f"{g}/{r}": scales(hits[g+"LL", r], hits[g+"EE", r])
                          for g in "PCM" for r in RULES},
            equal_age_and_overlap={f"{a}/{b}/{r}": paired(hits[a, r], hits[b, r])
                                   for a, b in matched() for r in RULES},
        )
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = compute()
    if args.check:
        if result != json.loads(OUT.read_text()):
            raise ValueError("C3g follow-ups differ")
        print("C3g relative gains and all three matched schedule pairs verified")
    else:
        OUT.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()

"""Enumerate all four-lag schedules before forming any comparisons."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import gcd
from pathlib import Path

from eval.c3g.schedule import census

HERE = Path(__file__).parent
ALL = {"".join(format(x, "X") for x in ages): ages
       for ages in combinations(range(1, 12), 4)}


def signature(ages):
    shared = sum(y-x == 1 for x, y in zip(ages, ages[1:]))
    return ages[0], ages[3], sum(ages), shared


def aligned(ages):
    return gcd(12, *(x-ages[0] for x in ages[1:])) > 1


def gap(name):
    return ALL[name][2] - ALL[name][1]


@dataclass(frozen=True)
class Pair:
    narrow: str
    wide: str
    keep: bool
    units: int  # thirds of a stratum

    @property
    def key(self):
        return self.narrow + "-" + self.wide


def match():
    groups = defaultdict(list)
    for name, ages in ALL.items():
        groups[signature(ages)].append(name)
    pairs = []
    for group in groups.values():
        for n, w in combinations(sorted(group, key=gap), 2):
            if gap(n) >= gap(w):
                raise ValueError("Ambiguous orientation")
            keep = not (aligned(ALL[n]) or aligned(ALL[w]))
            pairs.append(Pair(n, w, keep, 3 if len(group) == 2 else 1))
    return groups, sorted(pairs, key=lambda p: p.key)


GROUPS, PAIRS = match()
USED = sorted({s for p in PAIRS for s in (p.narrow, p.wide)})


def verify():
    sizes = [len(g) for g in GROUPS.values()]
    counts = (len(ALL), len(GROUPS), sizes.count(1), sizes.count(2), sizes.count(3),
              len(USED), len(PAIRS), sum(p.keep for p in PAIRS), sum(p.units for p in PAIRS))
    if counts != (330, 271, 213, 57, 1, 117, 60, 50, 174):
        raise ValueError(counts)
    for ages in ALL.values():
        census(ages, signature(ages)[3])
    if sum(signature(ALL[p.narrow])[3] == 1 for p in PAIRS) != 44:
        raise ValueError("Wrong overlap distribution")


def files():
    rows = ["id,first,last,age_sum,shared,inner_gap,stratum_size,aligned"]
    for name, ages in ALL.items():
        key = signature(ages)
        rows.append(",".join(map(str, (name, *key, gap(name), len(GROUPS[key]), int(aligned(ages))))))
    pairs = ["narrow,wide,keep,thirds"]
    pairs.extend(f"{p.narrow},{p.wide},{int(p.keep)},{p.units}" for p in PAIRS)
    return {"schedules.csv": "\n".join(rows)+"\n", "pairs.csv": "\n".join(pairs)+"\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    verify()
    for name, value in files().items():
        if args.write:
            (HERE/name).write_text(value)
        elif (HERE/name).read_text() != value:
            raise ValueError(name)
    print("Verified all 330 schedules, 58 matched strata and 60 comparisons")


if __name__ == "__main__":
    main()

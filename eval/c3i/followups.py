"""Exploratory checks on the archived C3i worlds. No fresh draws or scoring."""

import argparse
import gzip
import json

import numpy as np

from .model import N, OPENINGS, RULES, cells
from .routes import HERE, MATCHED, REACH, ROUTES, TICKS, TWIST


def paired(records):
    one = np.stack([records[s] for s in ROUTES if s.count("1") == 1])
    four = records["1111"]
    single, full = one[:, :, 0] <= TICKS, four[:, 0] <= TICKS
    gained, lost = (full & ~single).mean(), (single & ~full).mean()
    base = records["0000"]
    result = dict(one=single.mean(), four=full.mean(), gained=gained, lost=lost,
                  changed=gained+lost, net=gained-lost,
                  ever=single.mean()-(base[:, 0] <= TICKS).mean())
    for field, bit in (("sustained", 8), ("terminal", 16)):
        result[field] = ((one[:, :, 5] & bit) != 0).mean() - ((base[:, 5] & bit) != 0).mean()
    return result


def summarize():
    def mirror(route):
        return format(int(route, 2) ^ 9, "04b")

    if mirror(TWIST) != "0000" or set(map(mirror, REACH)) != {*MATCHED, "1111"}:
        raise ValueError("Reach decomposition changed")
    pairs = [[r, mirror(r)] for r in ROUTES if r < mirror(r)]
    rows = {}
    for rule in RULES:
        saved = json.loads((HERE/f"{rule}.json").read_text())
        with gzip.open(HERE/f"{rule}.bin.gz") as f:
            for opening in OPENINGS[:2]:
                f.read(N*12)
                records = {s: np.frombuffer(f.read(N*6), "u1").reshape(N, 6)
                           for s, _ in cells(rule)}
                stats = paired(records)
                effects = saved["effects"][opening]
                for metric, key in (("Extra", "net"), ("One", "ever")):
                    if abs(effects[metric]["estimate"]-stats[key]) > 1e-12:
                        raise ValueError((rule, opening, key))
                stats["reach"] = effects["Reach"]["estimate"]
                stats["implied_reach"] = (2*effects["Matched"]["estimate"]
                                          + effects["1111"]["estimate"])/3
                rows[f"{rule}/{opening}"] = stats
    return dict(worlds_per_opening=N, symmetry_pairs=pairs, rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    path = HERE/"followups.json"
    data = json.dumps(summarize(), indent=2, sort_keys=True)+"\n"
    if parser.parse_args().check:
        if path.read_text() != data:
            raise ValueError("C3i exploratory results changed")
    else:
        path.write_text(data)


if __name__ == "__main__":
    main()

"""Reconstruct the archived supports from continuing margins and their intersection."""

from collections import defaultdict
import csv
from itertools import combinations, product
from math import comb
from pathlib import Path


def read(name):
    with Path(__file__).with_name(name + ".csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def key(row):
    return tuple(int(row[f]) for f in "nmcab")


def reconstruct():
    """Fix x first supporters, y last supporters and their intersection k."""
    result = {}
    for n, m in product(range(1, 8), repeat=2):
        for c, a, b in product(range(min(n, m)+1), range(n+1), range(m+1)):
            alternatives = set()
            for x, y in product(range(c+1), repeat=2):
                if not (0 <= a-x <= n-c and 0 <= b-y <= m-c):
                    continue
                for k in range(max(0, x+y-c), min(x, y)+1):
                    alternatives.add((x, y, k, x+y-2*k))
            result[n, m, c, a, b] = alternatives
    return result


def check_records(records):
    rows = read("records")
    if list(map(key, rows)) != list(records):
        raise ValueError("missing, duplicated or misordered records")
    for row in rows:
        n, m, c, a, b = index = key(row)
        choices = records[index]
        if len(choices) != int(row["tables"]) or comb(n, a)*comb(m, b) != int(row["vectors"]):
            raise ArithmeticError(("multiplicity", index))
        for field, values in (("J", {y-k for x, y, k, t in choices}),
                              ("R", {x-k for x, y, k, t in choices}),
                              ("T", {t for x, y, k, t in choices})):
            if sorted(values) != list(map(int, row[field].split())):
                raise ArithmeticError((index, field))
            if (min(values), max(values)) != (int(row[field.lower()+"min"]),
                                               int(row[field.lower()+"max"])):
                raise ArithmeticError(("bounds", index, field))


def domains(index):
    n, m, c, a, b = index
    return {"all": True, "departures": c == m, "flips": a <= n//2 and b > m//2,
            "unanimous": b == m, "departures_unanimous": b == m == c}


def select(fields, mask):
    return tuple(fields["XYKT".index(f)] for f in mask if f != "-")


def check_supplements(records):
    rows = read("supplements")
    options = {("".join(s) or "-") for length in range(5) for s in combinations("XYKT", length)}
    expected = set(product(domains((1, 1, 0, 0, 0)), options))
    sufficient = defaultdict(set)
    ambiguous = set()
    for row in rows:
        domain, mask = row["domain"], row["extra"]
        expected.remove((domain, mask))
        observations = defaultdict(set)
        for index, states in records.items():
            if domains(index)[domain]:
                for x, y, k, t in states:
                    visible = select((x, y, k, t), mask)
                    # Reconstruct switches from the net and gross changes.
                    observations[index, visible].add(((t+y-x)//2, (t+x-y)//2))
        sizes = [len(observations)]
        for extract in (lambda p: p[0], lambda p: p[1], sum, tuple):
            sizes.append(sum(len(set(map(extract, pairs))) == 1
                             for pairs in observations.values()))
        if sizes != [int(row[f]) for f in ("records", "J", "R", "T", "both")]:
            raise ArithmeticError((domain, mask))
        if sizes[0] == sizes[-1]:
            sufficient[domain].add(mask)
        else:
            ambiguous.add((domain, mask))
    if expected:
        raise ValueError("missing supplements")
    for row in rows:
        masks = sufficient[row["domain"]]
        s = row["extra"]
        minimal = s in masks and all((s.replace(f, "") or "-") not in masks for f in s)
        if minimal != bool(int(row["minimal"])):
            raise ArithmeticError(("minimality", row))
    if read("minimal") != [r for r in rows if r["minimal"] == "1"]:
        raise ValueError("minimal archive")
    return ambiguous


def check_witnesses(records, missing):
    for row in read("witnesses"):
        domain, mask = row["domain"], row["extra"]
        missing.remove((domain, mask))
        index = key(row)
        pairs = set()
        for side in ("first", "second"):
            k, j, r, h = map(int, row[side].split())
            fields = k+r, k+j, k, j+r
            visible = " ".join(map(str, select(fields, mask))) or "-"
            if (fields not in records[index] or k+j+r+h != index[2] or
                    visible != row["visible"] or not domains(index)[domain]):
                raise ArithmeticError(("infeasible witness", row))
            pairs.add((j, r))
        if len(pairs) != 2:
            raise ArithmeticError(("identical changes", row))
    if missing:
        raise ValueError(("missing witness", missing))


if __name__ == "__main__":
    grid = reconstruct()
    check_records(grid)
    failures = check_supplements(grid)
    print("Records reconstructed", len(grid), "ambiguous formats", len(failures))
    check_witnesses(grid, failures)
    print("All supplement counts, minimal sets and witnesses checked")

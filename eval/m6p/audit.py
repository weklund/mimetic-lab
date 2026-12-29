"""Check archived histograms and reconstruct joint observations without the sweep."""

from collections import Counter
import csv
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check_counts():
    """Enumerate multisets of events instead of splitting the sample count."""
    rows = read("histograms")
    if [int(r["n"]) for r in rows] != list(range(13)):
        raise ValueError("histogram coverage")
    total = 0
    for n, row in enumerate(rows):
        signs = {}
        counts = Counter()
        for sample in combinations_with_replacement(range(8), n):
            known = tuple(x for x in sample if x not in (3, 5, 6))
            margin = sample.count(1) - sample.count(2)
            full = margin + sample.count(5) - sample.count(6)
            signs.setdefault(known, set()).add((full > 0) - (full < 0))
            counts["complete"] += 1
            counts["positive" if margin > 0 else "negative" if margin < 0 else "tied"] += 1
            counts["reversals"] += margin * full < 0
            counts["lost_to_tie"] += margin != 0 and full == 0
        counts["retained"] = len(signs)
        counts["guaranteed"] = sum(len(s) == 1 and 0 not in s for s in signs.values())
        if any(counts[k] != int(v) for k, v in row.items() if k != "n"):
            raise ArithmeticError(("histogram counts", n))
        total += counts["complete"]
    return total


def stay_counts(profile):
    """Each exit rate is a multiple of one fourth. Count 64 equiprobable draws."""
    return Counter(sum(2**i for i in range(3) if draw[i] >= profile[i])
                   for draw in product(range(4), repeat=3))


def check_joint():
    profiles = [stay_counts(p) for p in product(range(5), repeat=3)]
    recorded = read("profiles")
    if len(recorded) != len(profiles):
        raise ValueError("profile count")
    for i, row in enumerate(recorded):
        if int(row["profile"]) != i or any(
                F(row[f"stay{m}"]) != F(profiles[i][m], 64) for m in range(8)):
            raise ArithmeticError(("exit probabilities", i))
    laws = {}
    for row in read("laws"):
        key = row["b"], row["s"], row["h"], row["rule"], int(row["stay"])
        laws[key] = tuple(F(row[f"set{i}"]) for i in range(8))
    if len(laws) != 36*4*8:
        raise ValueError("conditional coverage")
    seen = set()
    for row in read("exits"):
        setting = row["b"], row["s"], row["h"]
        idx = int(row["profile"])
        if (setting, idx) in seen or not 0 <= idx < 125:
            raise ValueError("exit key")
        seen.add((setting, idx))
        # Work on the full joint distribution. Compare maximization before
        # summing over stayers with maximization after the roster is hidden.
        visible = F(0)
        hidden = [[F(0)]*4 for _ in range(8)]
        faced, excluded, left = [0]*3, [F(0)]*3, [0]*3
        for stay, weight in profiles[idx].items():
            for i in range(3):
                if not (stay >> i & 1):
                    left[i] += weight
                elif stay.bit_count() > 1:
                    faced[i] += weight
            for mask in range(8):
                mass = [weight * laws[(*setting, r, stay)][mask] for r in "VDWA"]
                visible += max(mass)
                for j in range(4):
                    hidden[mask][j] += mass[j]
                for i in range(3):
                    if mask >> i & 1:
                        excluded[i] += mass[0]
        def verify(field, expected):
            if row[field] != str(expected):
                raise ArithmeticError((setting, idx, field))
        verify("joint", visible / 256)
        verify("bare", sum(map(max, hidden)) / 256)
        for i in range(3):
            verify(f"inc{i}", excluded[i] / 64)
            verify(f"opp{i}", F(faced[i], 64))
            verify(f"adj{i}", excluded[i] / faced[i] if faced[i] else "-")
            verify(f"gone{i}", (excluded[i]+left[i]) / 64)
        rival = max(sum(hidden[m][j] for m in (1, 3, 5, 7)) for j in (1, 2, 3))
        verify("gap", (excluded[0] - rival) / 64)
    if len(seen) != 36*125:
        raise ValueError("incomplete joint grid")
    return len(seen)


if __name__ == "__main__":
    print("Histograms checked by multiset enumeration", check_counts())
    print("Exit settings checked by direct joint reconstruction", check_joint())

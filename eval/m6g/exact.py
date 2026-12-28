"""Static choice sets. All inputs here are artificial binary profiles."""

from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import perm


@cache
def choice(flags):
    """Uniform on the flagged people, falling back to everyone."""
    k = sum(flags)
    return tuple(Q(x, k) if k else Q(1, len(flags)) for x in flags)


def mixed(p):
    return tuple((x + Q(1, len(p))) / 2 for x in p)


def frame_counts(n):
    # A frame is four columns of n flags, in V,D,W,A order.
    columns = tuple(product((0, 1), repeat=n))
    counts = dict(n=n, frames=0, distinct3=0, unique3=0, alliance_zero=0,
                  unique4=0, identical_flags=0, alias_errors=0, alias_distinct=0,
                  deletions=0, deletion_errors=0, mixtures=0, mixture_errors=0)
    witness = None
    for v, d, w, a in product(columns, repeat=4):
        counts["frames"] += 1
        laws = tuple(map(choice, (v, d, w, a)))
        distinct = len(set(laws[:3])) == 3
        counts["distinct3"] += distinct
        if v == a:
            counts["identical_flags"] += 1
            counts["alias_errors"] += laws[0] != laws[3]
            counts["alias_distinct"] += distinct
            if distinct and witness is None:
                witness = (v, d, w, a)
        if not distinct or not all(1 in p for p in laws[:3]):
            continue
        counts["unique3"] += 1
        counts["alliance_zero"] += not any(a)
        counts["unique4"] += len(set(laws)) == 4 and 1 in laws[3]
        if n != 3:
            continue
        for i in range(n):
            reduced = [choice(x[:i] + x[i+1:]) for x in (v, d, w)]
            counts["deletions"] += 1
            counts["deletion_errors"] += len(set(reduced)) != 3 or sum(1 in p for p in reduced) != 2
        if len(set(a)) == 1:
            counts["mixtures"] += 1
            ok = mixed(laws[3]) == (Q(1, 3),)*3
            for p in laws[:3]:
                expected = tuple(Q(2, 3) if x else Q(1, 6) for x in p)
                ok &= mixed(p) == expected
            counts["mixture_errors"] += not ok
    return counts, witness


def independent(n):
    # Each nonempty proper subset occurs once. The whole group has two encodings.
    k = 2**n-2
    distinct = perm(k, 3) + 3*2*perm(k, 2)
    return dict(n=n, frames=16**n, distinct3=distinct*2**n, unique3=perm(n, 3)*2**n,
                alliance_zero=perm(n, 3), unique4=perm(n, 4), identical_flags=2**(3*n),
                alias_errors=0, alias_distinct=distinct,
                deletions=n*perm(n, 3)*2**n if n == 3 else 0, deletion_errors=0,
                mixtures=2*perm(n, 3) if n == 3 else 0, mixture_errors=0)


def completions():
    return [dict(unselected_first=x, unselected_second=y,
                 excess=((1-Q(1+x, 2))+(0-Q(y, 2)))/2)
            for x, y in product((0, 1), repeat=2)]


def evaluate():
    rows, witnesses = [], []
    for n in (2, 3, 4):
        row, witness = frame_counts(n)
        if row != independent(n):
            raise ValueError(f"enumeration and counting argument disagree at n={n}: {row}")
        rows.append(row)
        if witness:
            witnesses.append(dict(n=n, **{key: "".join(map(str, x))
                                          for key, x in zip("VDWA", witness, strict=True)}))
    two, three, four = rows
    cases = completions()
    checks = {
        "L902": two["frames"] == 256 and two["distinct3"] == 48 and two["unique3"] == 0,
        "L903": three["frames"] == 4096 and three["unique3"] == 48 and three["alliance_zero"] == 6,
        "L904": [r["unique4"] for r in rows] == [0, 0, 24] and four["frames"] == 65536,
        "L905": all(r["identical_flags"] and not r["alias_errors"] for r in rows) and bool(witnesses),
        "L906": sorted(r["excess"] for r in cases) == [Q(-1, 4), 0, 0, Q(1, 4)],
        "L907": three["deletions"] == 144 and three["deletion_errors"] == 0,
        "L908": three["mixtures"] == 12 and three["mixture_errors"] == 0,
    }
    return {"frames.csv": rows, "witnesses.csv": witnesses, "completions.csv": cases,
            "verdicts.csv": [dict(claim=k, status="reproduced" if v else "refuted")
                             for k, v in checks.items()]}

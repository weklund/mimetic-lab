"""Enumerate complete histograms independently of the signed Lean formulas."""

from collections import defaultdict
from math import comb


def histograms(n, cells=8):
    if cells == 1:
        yield (n,)
        return
    for count in range(n + 1):
        for rest in histograms(n - count, cells - 1):
            yield (count, *rest)


def margins(row):
    def included(bit):
        return sum(count for mask, count in enumerate(row) if mask & bit)
    return row[1] - row[2], included(1) - included(2)


def retained(row):
    return row[0], row[1], row[2], row[4], row[7], row[3] + row[5] + row[6]


def sweep(require):
    tables, first = [], None
    example = (2, 3, 1, 0, 0, 0, 4, 0)
    require("L986", margins(example) == (2, -2), "ten-group reversal")
    for n in range(13):
        grouped = defaultdict(set)
        positive = negative = tied = reversed_count = tied_after = 0
        for counts in histograms(n):
            d, total = margins(counts)
            grouped[retained(counts)].add(total)
            positive += d > 0
            negative += d < 0
            tied += d == 0
            tied_after += d != 0 and total == 0
            if d * total < 0:
                reversed_count += 1
                if first is None:
                    first = (n, counts)
        size = positive + negative + tied
        require("L986", size == comb(n+7, 7) and len(grouped) == comb(n+5, 5),
                f"composition counts n={n}")
        guaranteed = 0
        for seen, values in grouped.items():
            _, a, b, _, _, m = seen
            d = a - b
            ok = (values == set(range(d-m, d+m+1))
                  and (min(values) > 0) == (d > m)
                  and (max(values) < 0) == (d < -m)
                  and (0 in values) == (abs(d) <= m))
            require("L986", ok, f"retained {seen}")
            guaranteed += min(values) > 0 or max(values) < 0
        tables.append(dict(n=n, complete=size, positive=positive, negative=negative, tied=tied,
                           reversals=reversed_count, lost_to_tie=tied_after,
                           retained=len(grouped), guaranteed=guaranteed))
    require("L986", first is not None and first[0] == 3, f"first reversal {first}")
    witnesses = [("announced", example)]
    if first is not None:
        witnesses.insert(0, ("first", first[1]))
    return tables, [dict(case=name, n=sum(row), histogram=" ".join(map(str, row)),
                         d=margins(row)[0], total=margins(row)[1]) for name, row in witnesses]

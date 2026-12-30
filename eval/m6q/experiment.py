"""M6q. Exact tests on a finite grid of paired ballots."""

from collections import Counter
from pathlib import Path

from .ballots import LIMIT, Record, labeled, verify_counts
from .records import coarse, compare, encode

ROOT = Path(__file__).resolve().parent
CLAIMS = tuple(f"L{i}" for i in range(997, 1004))


def span(lo, hi):
    return set(range(lo, hi+1))


def evaluate():
    records = labeled()
    verify_counts(records)
    groups = coarse(records)
    failures = {}

    def require(claim, condition, context):
        if not condition:
            failures.setdefault(claim, context)

    rows, examples = [], {}
    minima = {}
    by_n = {n: Counter() for n in range(1, LIMIT+1)}
    for key, counts in records.items():
        n, m, c, a, b = key
        j = {t.j for t in counts}
        r = {t.r for t in counts}
        totals = {t.j+t.r for t in counts}
        lo, hi, p, q = key.windows()
        v = key.bounds()
        label = encode(key)
        require("L997", j == span(v["jmin"], v["jmax"]), "J " + label)
        require("L997", r == span(v["rmin"], v["rmax"]), "R " + label)
        require("L997", (min(totals), max(totals)) == (v["tmin"], v["tmax"]), "T " + label)
        require("L997", (0 in totals) == (max(lo, p) <= min(hi, q)), "zero " + label)
        gap = totals != span(min(totals), max(totals))
        fixed = lo == hi and p == q
        require("L1000", gap == (fixed and min(totals) < max(totals)), "gap " + label)
        if gap:
            require("L1000", totals == set(range(min(totals), max(totals)+1, 2)), "step " + label)
        pooled = {u for u, _ in groups[n, m, a, b]}
        require("L1001", min(pooled) == 0, "tallies " + label)
        narrow = max(j)-min(j) < max(pooled)-min(pooled)
        row = dict(**key._asdict(), vectors=counts.total(), tables=len(counts),
                   L=lo, U=hi, P=p, Q=q, **v, J=encode(sorted(j)), R=encode(sorted(r)),
                   T=encode(sorted(totals)), gap=int(gap), coarse_min=min(pooled),
                   coarse_max=max(pooled), narrowed=int(narrow))
        rows.append(row)
        for case, applies in (("announced", key == Record(4, 2, 2, 2, 2)),
                              ("gap", gap), ("forced", min(j) > 0),
                              ("exit ambiguity", key.exits_only and key.flip and 0 in totals
                               and max(j) > 0 and b == m),
                              ("zero J with losses", min(j) == 0 and min(totals) > 0)):
            if applies and case not in examples:
                examples[case] = dict(case=case, **key._asdict(), J=row["J"], R=row["R"], T=row["T"])

        if not key.exits_only:
            continue
        require("L997", (0 in totals) == (b <= a <= b+n-m), "departures " + label)
        if not key.flip:
            continue
        frozen = 0 in totals
        if frozen:
            require("L998", max(j) > 0, "no alternative " + label)
            require("L998", n != m, "fixed roster " + label)
            for kind in (["majority", "unanimity"] if b == m else ["majority"]):
                index = n, a, kind
                minima[index] = min(minima.get(index, n), n-m)
        by_n[n].update(flips=1, unchanged=frozen, forced=min(j) > 0,
                       ambiguous=len(j) > 1, unanimous=b == m,
                       unanimous_unchanged=b == m and frozen,
                       eligible=m >= 2, eligible_forced=m >= 2 and min(j) > 0)

    thresholds = []
    for n in by_n:
        for a in range(n//2+1):
            maj = minima.get((n, a, "majority"))
            all_yes = minima.get((n, a, "unanimity"))
            expected = (n-2*a+1, n-a) if a else (None, None)
            require("L997", (maj, all_yes) == expected, f"threshold n={n} a={a}")
            thresholds.append(dict(n=n, a=a, majority=maj if maj is not None else "-",
                                   unanimity=all_yes if all_yes is not None else "-"))
    require("L997", examples["announced"]["J"] == "0 1 2", "announced")
    summary = Counter()
    for counts in by_n.values():
        summary.update(counts)
    require("L998", summary["unanimous_unchanged"] > 0, "missing unanimous example")
    for n, counts in [("all", summary), *by_n.items()]:
        if n == "all" or n >= 4:
            require("L999", 2*counts["eligible_forced"] > counts["eligible"],
                    f"n={n} forced={counts['eligible_forced']} of {counts['eligible']}")
    # A single contribution in a Counter may still have type bool.
    departures = [dict(n=n, **{k: int(counts[k]) for k in summary})
                  for n, counts in [*by_n.items(), ("all", summary)]]
    narrower = sum(row["narrowed"] for row in rows)
    forced = sum(row["jmin"] > 0 for row in rows)
    require("L1001", forced > 0, "no forced case")
    require("L1001", 2*narrower > len(rows), f"narrower={narrower} of {len(rows)}")
    formats, extra, witnesses = compare(records, groups)
    index = {(row["domain"], row["extra"]): row for row in extra}

    def exact(domain, mask):
        item = index[domain, mask]
        return item["records"] == item["both"]

    require("L1002", exact("unanimous", "XY"), "unanimous XY")
    require("L1002", not exact("flips", "XY"), "no ambiguous flip")
    minimal = [row for row in extra if row["minimal"]]
    full = {row["extra"] for row in minimal if row["domain"] == "all"}
    require("L1003", full == {"XYK", "XYT"}, "minimal " + encode(sorted(full)))
    require("L1003", exact("departures_unanimous", "X")
            and not exact("departures_unanimous", "-"), "departures and unanimity")
    coverage = [dict(rosters=len({k[:3] for k in records}), vectors=formats[-1]["records"],
                     tables=formats[-2]["records"], records=len(rows),
                     gaps=sum(row["gap"] for row in rows), forced=forced, narrowed=narrower)]
    verdicts = [dict(claim=k, status="refuted" if k in failures else "reproduced",
                     first_failure=failures.get(k, "-")) for k in CLAIMS]
    return dict(records=rows, examples=list(examples.values()), thresholds=thresholds,
                departures=departures, coverage=coverage, formats=formats, supplements=extra,
                minimal=minimal, witnesses=witnesses, verdicts=verdicts)

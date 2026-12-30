"""Compare what an observer can infer from each permitted record."""

from collections import Counter, defaultdict

FIELDS = "XYKT"
MASKS = tuple("".join(f for i, f in enumerate(FIELDS) if mask >> i & 1)
              for mask in range(16))
DOMAINS = ("all", "departures", "flips", "unanimous", "departures_unanimous")


def domains(key):
    yield "all"
    if key.exits_only:
        yield "departures"
    if key.flip:
        yield "flips"
    if key.b == key.m:
        yield "unanimous"
        if key.exits_only:
            yield "departures_unanimous"


def observation(t, mask):
    return tuple(v for f, v in zip(FIELDS, t.fields(), strict=True) if f in mask)


def identified(pairs):
    return dict(records=1,
                J=int(len({j for j, r in pairs}) == 1),
                R=int(len({r for j, r in pairs}) == 1),
                T=int(len({j+r for j, r in pairs}) == 1),
                both=int(len(pairs) == 1))


def coarse(records):
    """No external population bound. A different overlap is a valid completion."""
    grouped = defaultdict(set)
    for (n, m, c, a, b), cells in records.items():
        grouped[n, m, a, b].update((t.j, t.r) for t in cells)
    return grouped


def encode(values):
    return " ".join(map(str, values))


def compare(records, grouped):
    summaries = defaultdict(Counter)
    witnesses = {}
    for key, counts in records.items():
        by_domain = list(domains(key))
        for mask in MASKS:
            groups = defaultdict(dict)
            for t in sorted(counts):
                groups[observation(t, mask)].setdefault((t.j, t.r), t)
            for visible, pairs in sorted(groups.items()):
                flags = identified(pairs)
                for domain in by_domain:
                    summaries[domain, mask].update(flags)
                    if not flags["both"] and (domain, mask) not in witnesses:
                        first, second = list(pairs.values())[:2]
                        witnesses[domain, mask] = dict(
                            domain=domain, extra=mask or "-", **key._asdict(),
                            visible=encode(visible) or "-", first=encode(first),
                            second=encode(second))
    supplements = []
    for domain in DOMAINS:
        sufficient = {s for s in MASKS if summaries[domain, s]["records"]
                      == summaries[domain, s]["both"]}
        for mask in MASKS:
            minimal = mask in sufficient and not any(set(s) < set(mask) for s in sufficient)
            supplements.append(dict(domain=domain, extra=mask or "-",
                                    **summaries[domain, mask], minimal=int(minimal)))
    # One observation per linked vector pair or per anonymous table with roster
    # and tallies. Direct linkage was compared with all table counts in labeled().
    tally = Counter()
    for pairs in grouped.values():
        tally.update(identified(pairs))
    linked = sum(counts.total() for counts in records.values())
    # X,Y,K,T determine all four cells because c is known.
    anonymous = summaries["all", "XYKT"]
    if anonymous["records"] != sum(len(counts) for counts in records.values()):
        raise ArithmeticError("anonymous table coverage")
    formats = [dict(format="Tallies", **tally), dict(format="Rosters", **summaries["all", ""]),
               dict(format="Anonymous", **anonymous),
               dict(format="Linked", records=linked, J=linked, R=linked, T=linked, both=linked)]
    return formats, supplements, list(witnesses.values())

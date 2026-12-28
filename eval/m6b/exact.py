"""Independent finite checks on the registered laws and observation limits."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations, product

import numpy as np

from . import choice, loss, motives
from .common import SIGNS, effect, require


@cache
def slot(p, step, tilt):
    """Enumerate all possible integer draws conditional on a particular shock."""
    u = np.arange(80000, dtype=np.uint32)
    skip = loss.mask(u, p, step, tilt)
    require(int(skip.sum()) == 400*step, "unequal loss")
    kept = (~skip & (u < p*800)).sum()
    return F(int(kept), len(u))


def loss_checks():
    laws = []
    for profile, n in loss.PROFILES:
        for step, name in loss.GRID:
            theory = loss.law(profile, step, name)
            ps, vs = loss.TILTS[name] if step else (None, None)
            observed = []
            for j, tilt in enumerate((None, ps, None, vs)):
                base = 45 if j == 3 and profile != "null" else 35
                shifts = [0]
                if profile == "varying":
                    shifts = [2*a+3*b+2*c+(15*d if j == 3 else 0) for a, b, c, d in SIGNS]
                observed.append(sum(slot(base+s, step, tilt) for s in shifts)/len(shifts))
            r = F(step, 200)
            corners = [effect(x + z*r for x, z in zip(observed, fill))
                       for fill in product((0, 1), repeat=4)]
            available = effect(x/(1-r) for x in observed)
            require((min(corners), max(corners), available) ==
                    (theory["minimum"], theory["maximum"], theory["available"]),
                    "Q1 analytic or enumeration error")
            laws.append([profile, n, step, name, str(min(corners)), str(max(corners)),
                         str(available), str(theory["crossing"])])
    # Units per 200. Both hidden arms split their ten missing answers evenly.
    witness = []
    for fills in ((5, 0, 5, 10), (5, 10, 5, 0)):
        full = [[65+x, 75-x, 60] for x in fills]
        seen = [[t-x, o-(10-x), b, 10] for (t, o, b), x in zip(full, fills)]
        require(seen == [[65, 65, 60, 10]]*4, "witness observables differ")
        witness.append(dict(complete=full, gap=str(F(effect(t for t, _, _ in full), 200))))
    require(len(laws) == 155 and [w["gap"] for w in witness] == ["1/20", "-1/20"], "L789")
    return dict(laws=laws, observed_per_200=[65, 65, 60, 10], completions=witness)


def transport():
    """Find a feasible joint table per possible O-to-T count using only margins."""
    source, dest = (35, 35, 30), (45, 25, 30)
    feasible = {}
    for k in range(source[1]+1):
        for stay in range(source[0], -1, -1):
            first = (stay, k, dest[0]-k-stay)
            if any(not 0 <= x <= cap for x, cap in zip(first, source)):
                continue
            # Fill alternative names, preserving O where possible, then abstentions.
            table = [None]*3
            needed = dest[1]
            for i in (1, 0, 2):
                other = min(needed, source[i]-first[i])
                needed -= other
                table[i] = [first[i], other, source[i]-first[i]-other]
            if not needed:
                require(tuple(map(sum, table)) == source and tuple(map(sum, zip(*table))) == dest,
                        "incorrect coupling")
                feasible[k] = table
                break
    return feasible


def choice_checks():
    laws = {}
    for case in choice.RATES:
        rows = choice.arms(case)
        t, o = (effect(F(row[j], 1000) for row in rows) for j in (0, 1))
        effects = choice.truth(case)
        require(effects["T"] == t and effects["A"] == t+o and effects["S"] == t-o
                and 2*t == effects["A"]+effects["S"], "identity failed")
        laws[case] = {k: str(v) for k, v in effects.items()}
    tables = transport()
    require(set(tables) == set(range(36)) and len(laws) == 6, "L790")
    return dict(effects=laws, feasible_counts=list(tables),
                witnesses={str(k): tables[k] for k in (0, 10, 35)})


def motive_checks():
    fair = (F(7, 20), F(7, 20), F(3, 10))
    laws = {r: [motives.probabilities(r, p) for p in motives.PROBES] for r in motives.RULES}
    original = {r: [fair, fair, fair, row[0]] for r, row in laws.items()}
    require(all(row == original["M"] and effect(x[0] for x in row) == F(1, 10)
                for row in original.values()), "original arms differ")
    ungated = [fair, laws["L"][0], fair, laws["L"][0]]
    require(effect(x[0] for x in ungated) == 0 and laws["F"] == laws["M"], "L791")
    for rule, template in motives.TEMPLATES.items():
        for s, cells in zip(template, laws[rule], strict=True):
            require(cells == (F(7+2*s, 20), F(7-2*s, 20), F(3, 10)), "template disagrees")
    subsets = []
    for n in range(6):
        for cols in combinations(range(1, 6), n):
            classes = {}
            for rule, row in laws.items():
                key = tuple(row[i] for i in cols)
                classes[key] = classes.get(key, "") + rule
            subsets.append(dict(probes=[motives.PROBES[j] for j in cols], groups=list(classes.values())))
    minimum = {}
    for k in (5, 6):
        valid = [row["probes"] for row in subsets
                 if all(len(set(g) & set(motives.RULES[:k])) <= 1 for g in row["groups"])]
        minimum[str(k)] = [x for x in valid if len(x) == len(valid[0])]
        require(list(motives.PROBES[1:k]) in minimum[str(k)], "L792")
    return (dict(vectors={r: [[str(x) for x in arm] for arm in row] for r, row in laws.items()},
                 ungated_gap=0), dict(subsets=subsets, minimum=minimum))


def audit():
    missing, selection = loss_checks(), choice_checks()
    matched, separation = motive_checks()
    return dict(L789=missing, L790=selection, L791=matched, L792=separation)

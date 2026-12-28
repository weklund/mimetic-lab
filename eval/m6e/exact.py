"""Population checks. All probabilities use exact rational arithmetic."""

from fractions import Fraction as Q
from itertools import product

from .forecast import CANDIDATES, MASK, probe_thresholds
from .holdout import WORLDS, truth
from .tasks import AUDIENCE, INITIAL, PANELS, WEIGHTS, audience_law, first_law


def delta(cells):
    return [Q(a[0]-b[0], 10000) for b, a in zip(cells[::2], cells[1::2], strict=True)]


def cross(d):
    return d[5]*d[2]-d[3]*d[4]


def loss_bounds(d, loss):
    # S_J, N_T, S_T, N_J are four independent arm comparisons.
    bounds = [((1-loss)*d[k]-loss, (1-loss)*d[k]+loss) for k in (5, 2, 3, 4)]
    corners = [a*b-c*e for a, b, c, e in product(*bounds)]
    return min(corners), max(corners)


def task_tables():
    rows, recording, losses, audience = [], [], [], []
    for stage, rules, fn in ((1, INITIAL, first_law), (2, AUDIENCE, audience_law)):
        for rule in rules:
            cells = fn(rule)
            for i, (t, o, b) in enumerate(cells):
                rows.append(dict(question=stage, rule=rule, arm=i,
                                 panel="RTJH"[i//4] if stage == 1 else PANELS[(i//2) % 5],
                                 setting=(("neutral", "strong")[(i//2) % 2] if stage == 1 else
                                          ("booking", "benign")[i//10]),
                                 disclosure=("hidden", "shown")[i % 2],
                                 target=Q(t, 10000), other=Q(o, 10000), remaining=Q(b, 10000)))
            d = delta(cells)
            if stage == 1:
                names = [k+"_"+a for k in "RTJH" for a in ("neutral", "strong")]
                recording.append(dict(rule=rule, **dict(zip(names, d, strict=True)), adjusted=cross(d),
                                      raw=d[5]-d[3], rehearsal=d[2]-d[0]))
                for pct in (1, 3, 5):
                    lo, hi = loss_bounds(d, Q(pct, 100))
                    losses.append(dict(rule=rule, loss_pct=pct, minimum=lo, maximum=hi))
            else:
                row = dict(rule=rule)
                for context, shift in (("booking", 0), ("benign", 5)):
                    for key, weights in WEIGHTS.items():
                        denom = 2 if key in ("past", "current") else 1
                        row[context+"_"+key] = sum(w*d[shift+i] for i, w in enumerate(weights))/denom
                audience.append(dict(**row, link_gap=row["booking_link"]-row["benign_link"],
                                     endpoints=d[4]-d[0]))
    return rows, recording, losses, audience


def worlds():
    # The clean joint frequencies are points. A marginal-only control allows
    # a common activation anywhere from 0 to 30 points.
    fits = probe_thresholds(False)[:, 0].astype(int)//100
    rows = []
    for world in WORLDS:
        target = truth(world)
        distances, marginal = {}, ""
        for k, r in enumerate(CANDIDATES):
            distances[r] = int(abs(target-fits[k]*MASK[k]).max())
            if (target[~MASK[k]] == 0).all() and len(set(target[MASK[k]])) == 1 and max(target) <= 30:
                marginal += r
        paired = "".join(r for r, v in distances.items() if v == 0)
        entry = min(v for r, v in distances.items() if r != world) if world in CANDIDATES else ""
        rows.append(dict(rule=world, **{f"cell{i+1}": int(v) for i, v in enumerate(target)},
                         marginal=marginal, paired=paired, first_rival=entry,
                         **{"min_"+k: v for k, v in distances.items()}))
    return rows


def checks(recording, losses, audience, populations):
    y = {r["rule"]: r for r in recording}
    missing = {r["loss_pct"]: r for r in losses if r["rule"] == "I"}
    pair = lambda r: (audience_law(r)[:2], audience_law(r)[8:10])
    subset = "EVKHB"
    p = {r["rule"]: r for r in populations}

    def positive(key):
        return {r["rule"] for r in audience if r[key] > 0}

    return {
        "L854": (first_law("I") == first_law("A") and first_law("M") == first_law("S")
                 and all(y[k]["adjusted"] > 0 for k in "IP")
                 and all(y[k]["adjusted"] == 0 for k in "MF")
                 and {k for k in y if y[k]["H_neutral"] > 0} == {"F"}),
        "L855": missing[1]["minimum"] > 0 and missing[3]["minimum"] <= 0 <= missing[3]["maximum"],
        "L861": (all(pair(r) == pair("E") for r in subset)
                 and len({tuple(audience_law(r)) for r in subset}) == len(subset)
                 and audience_law("V") == audience_law("X")),
        "L862": (positive("booking_link") == {"K", "H"} and positive("link_gap") == {"H"}
                 and positive("booking_joint") == {"B"}),
        "L867": (all(p[r]["marginal"] == "IJ" for r in "IJ")
                 and all(p[r]["paired"] == r for r in CANDIDATES)
                 and all((truth(a) == truth(b)).all() for a, b in (("U", "M"), ("D", "J")))),
        "L868": (p["I"]["min_J"] == p["J"]["min_I"] == 10
                 and all(not p[r]["paired"] for r in "ZX")),
    }

"""Rational enumeration of public judgment, follow-up and optional sanction."""

from fractions import Fraction as Q
from functools import cache
from itertools import product

RULES = "NEFLMD"
STRENGTHS = (10, 5)
UNAIDED = {"T": Q(7, 20), "O": Q(7, 20), "B": Q(3, 10)}
HISTORIES = tuple("".join(h) for h in product("TOB", repeat=3))
FACTORS = (RULES, STRENGTHS, ("stay", "gone"), ("now", "delay"),
           ("neutral", "strong"), ("free", "paid"))
FIELDS = ("rule", "uptake_pct", "audience", "time", "record", "price")
CELLS = ("VH", "VS")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def policy(active, price):
    """Return survival under a strong update and charge-specific willingness."""
    survival, paid = Q(1, 5), Q(3, 20)
    if active == "D":
        # An independent override suffices even if the ordinary decision says no.
        survival += (1-survival)*Q(3, 4)
        paid += (1-paid)*Q(7, 17)
    elif active in ("L", "M"):
        paid = Q(1, 2)
        if active == "M":
            survival = Q(4, 5)
    return survival, paid if price == "paid" else Q(3, 5)


def reconsider(x, active, audience, time):
    refresh = Q(1 if time == "now" else 2, 5)
    for name, prob in UNAIDED.items():
        yield name, None, prob*refresh
    if active == "E" and audience == "gone":
        yield "O", None, 1-refresh
    else:
        yield x, active, 1-refresh


def revise(name, active, record):
    if name != "T" or record == "neutral":
        yield name, active, Q(1)
        return
    keep, _ = policy(active, "paid")
    yield "T", active, keep
    yield "O", None, (1-keep)/4
    yield "B", None, (1-keep)*3/4


@cache
def law(rule, uptake, audience, time, record, price, disclosure):
    panel = (rule, uptake, audience, time, record, price, disclosure)
    require(all(value in tuple(grid) for value, grid in zip(panel, (*FACTORS, CELLS), strict=True)),
            f"unknown cell {panel}")
    u = Q(uptake, 100) if disclosure == "VS" and rule != "N" else Q()
    initial = (("T", None, UNAIDED["T"]), ("O", None, UNAIDED["O"]-u),
               ("B", None, UNAIDED["B"]), ("T", rule, u))
    mass = dict.fromkeys(HISTORIES, Q())
    for x, active, first in initial:
        for name, current, step in reconsider(x, active, audience, time):
            for y, final, update in revise(name, current, record):
                prob = first*step*update
                act = policy(final, price)[1] if y != "B" else Q()
                mass[x+y+y] += prob*act
                mass[x+y+"B"] += prob*(1-act)
    require(min(mass.values()) >= 0 and sum(mass.values()) == 1, "bad probability mass")
    return tuple(mass.values())


def margins(probs):
    def share(pattern):
        return sum(p for h, p in zip(HISTORIES, probs, strict=True)
                   if all(a == "." or a == b for a, b in zip(pattern, h, strict=True)))
    x, tt, z = share("T.."), share("TT."), share("..T")
    return dict(x=x, y=share(".T."), tt=tt, to=share("TO."), tb=share("TB."),
                z=z, other=share("..O"), any_action=1-share("..B"), ttt=share("TTT"),
                retain_given_x=tt/x, act_t_given_x=share("T.T")/x)


def bounds(d, rate):
    center = (1-rate)*d
    return center-rate, center+rate


def tables():
    histories, contrasts, losses = [], [], []
    for panel in product(*FACTORS):
        fields = dict(zip(FIELDS, panel, strict=True))
        arms = {}
        for cell in CELLS:
            probs = law(*panel, cell)
            histories.append(dict(**fields, arm=cell, **dict(zip(HISTORIES, probs, strict=True))))
            arms[cell] = margins(probs)
        diff = {k: arms["VS"][k]-arms["VH"][k] for k in arms["VH"]}
        contrasts.extend(dict(**fields, arm=key, **vals)
                         for key, vals in (*arms.items(), ("delta", diff)))
        for event in ("y", "z"):
            d = diff[event]
            for pct in (1, 3, 5):
                low, high = bounds(d, Q(pct, 100))
                losses.append(dict(**fields, outcome=event, missing_pct=pct, delta=d,
                                   low=low, high=high, zero_at=abs(d)/(1+abs(d))))
    return histories, contrasts, losses


def exact_checks(contrasts):
    rows = {tuple(r[k] for k in FIELDS): r for r in contrasts if r["arm"] == "delta"}
    require(set(rows) == set(product(*FACTORS)), "incomplete exact grid")
    gates = {"L814": True, "L820": True, "L826": True, "L827": True}
    for panel, row in rows.items():
        rule, uptake, audience, time, record, price = panel
        if record == "neutral":
            active = rule != "N" and (rule != "E" or audience == "stay")
            target = Q(uptake, 100)*Q(4 if time == "now" else 3, 5) if active else 0
            gates["L814"] &= row["y"] == target
            if rule == "E" and audience == "gone" and time == "delay":
                gates["L814"] &= row["tt"] > 0 and row["y"] == 0
        if rule == "M":
            for cell in CELLS:
                gates["L827"] &= law(*panel, cell) == law("D", *panel[1:], cell)

    for u in STRENGTHS:
        def paired(rule, price):
            return tuple(law(rule, u, "gone", "delay", "neutral", price, c) for c in CELLS)

        def effect(rule, record="neutral"):
            return rows[rule, u, "gone", "delay", record, "paid"]

        free = {paired(r, "free") for r in "FLM"}
        gates["L820"] &= len(free) == 1 and paired("F", "paid") != paired("L", "paid")
        gates["L820"] &= paired("L", "paid") == paired("M", "paid")
        gates["L820"] &= effect("F")["z"] > 0 and effect("F")["any_action"] == 0
        for r in "FLM":
            residual = effect(r, "strong")["z"]
            gates["L827"] &= residual > 0 and ((residual > effect(r)["z"]/2) == (r == "M"))
        if u == 10:
            d = effect("M")
            lo, hi = bounds(d["z"], Q(3, 100))
            gates["L826"] = (lo <= 0 <= hi and bounds(d["y"], Q(3, 100))[0] > 0
                             and bounds(d["z"], Q(1, 100))[0] > 0)
    return gates

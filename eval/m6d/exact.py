"""Population contrasts and exact checks including the M6c archive bridge."""

import csv
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from .laws import (ALL_RULES, ARMS, FACTORS, FIELDS, HISTORIES, RECORDS, UPTAKES,
                   difference, law, margins, require)


def tables():
    histories, effects, comparisons, grid = [], [], [], {}
    for panel in product(*FACTORS):
        meta = dict(zip(FIELDS, panel, strict=True))
        arms = {}
        for arm in ARMS:
            probs = law(*panel, arm)
            histories.append(dict(**meta, arm=arm, **dict(zip(HISTORIES, probs, strict=True))))
            arms[arm] = margins(probs)
        grid[panel] = difference(arms["shown"], arms["hidden"])
        effects.extend(dict(**meta, arm=k, **v) for k, v in (*arms.items(), ("delta", grid[panel])))
    for rule, private, record in product(ALL_RULES, UPTAKES, RECORDS):
        a = grid[rule, private, "public", "hold", record, "limited"]
        r = grid[rule, private, "public", "release", record, "limited"]
        b = grid[rule, private, "private", "hold", record, "limited"]
        o = grid[rule, private, "public", "hold", record, "open"]
        comparisons.append(dict(rule=rule, private_pct=private, record=record,
                                release_y=a["y"]-r["y"], release_z=a["z"]-r["z"],
                                raw_y=a["y"]-b["y"], raw_z=a["z"]-b["z"],
                                known=Q(private, 10)*a["y"]-b["y"],
                                adjusted=a["y"]*b["x"]-b["y"]*a["x"],
                                limited_z=a["z"], open_z=o["z"], menu_z=o["z"]-a["z"],
                                open_other=o["other"], open_any=o["any_action"],
                                open_off=o["off"], open_withheld=o["withheld"], open_w=o["w"]))
    return histories, effects, comparisons


def swaps():
    rows = []
    for m, d in product((0, 20, 40), repeat=2):
        def pair(rule, pct):
            return tuple(law(rule, 10, "public", "hold", "strong", "open", a, Q(pct, 100))
                         for a in ARMS)
        def delta(arms):
            return margins(arms[1])["z"]-margins(arms[0])["z"]
        left, right = pair("M", m), pair("D", d)
        mz, dz = delta(left), delta(right)
        rows.append(dict(m_pct=m, d_pct=d, m_z=mz, d_z=dz, gap=mz-dz,
                         identical_histories=int(left == right)))
    return rows


def compatible():
    path = Path(__file__).parents[1]/"m6c"/"histories.csv"
    with path.open() as f:
        prior = {(r["rule"], r["record"], r["arm"]): tuple(Q(r[h]) for h in HISTORIES)
                 for r in csv.DictReader(f) if (r["uptake_pct"], r["audience"], r["time"], r["price"])
                 == ("10", "gone", "delay", "paid")}
    for rule, private, record, arm in product("NFLDM", UPTAKES, RECORDS, ARMS):
        new = law(rule, private, "public", "hold", record, "limited", arm)
        if prior[rule, record, "VH" if arm == "hidden" else "VS"] != new:
            return False
    return True


def checks(effects, comparisons, sensitivity):
    result = dict.fromkeys(("L834", "L835", "L836", "L841", "L847", "L848", "L849"), True)
    result["L834"] = compatible()
    for rule, u, v, reminder, record, menu, arm in product(*FACTORS, ARMS):
        p = law(rule, u, v, reminder, record, menu, arm)
        if menu == "open":
            limited = law(rule, u, v, reminder, record, "limited", arm)
            result["L834"] &= all(sum(p[i:i+3]) == sum(limited[i:i+3]) for i in range(0, 27, 3))
        if reminder == "release":
            hold = law(rule, u, v, "hold", record, menu, arm)
            result["L834"] &= all(sum(p[i:i+9]) == sum(hold[i:i+9]) for i in range(0, 27, 9))
        if rule in ("I", "S"):
            rival = "M" if rule == "I" else "D"
            result["L836"] &= p == law(rival, u, v, reminder, record, menu, arm)
    data = {(r["rule"], r["private_pct"], r["record"]): r for r in comparisons}
    require(len(data) == len(ALL_RULES)*len(UPTAKES)*2, "missing exact comparisons")
    result["L835"] = all(r["release_y"] == 0 for r in comparisons if r["record"] == "neutral")
    for u in UPTAKES:
        s = {k: data[k, u, "strong"] for k in ALL_RULES}
        for key in ("release_y", "release_z"):
            result["L835"] &= s["D"][key] == 2*s["P"][key] > s["M"][key] == 0
        if u == 5:
            result["L841"] &= (s["M"]["raw_y"] > 0 and s["D"]["raw_y"] > 0
                               and s["D"]["adjusted"] > s["M"]["adjusted"] == 0)
        if u == 0:
            result["L841"] &= all(r["adjusted"] == 0 for r in comparisons if r["private_pct"] == 0)
        result["L847"] &= (all(s[k]["open_z"] > 0 for k in "FLDM")
                           and s["M"]["limited_z"] == s["D"]["limited_z"]
                           and s["M"]["open_z"] > s["D"]["open_z"])
        result["L849"] &= s["F"]["open_w"] == 4*s["M"]["open_w"] > s["D"]["open_w"] == 0
    result["L849"] &= all(r["w"] == 0 for r in effects if r["menu"] == "limited")
    result["L848"] = (len(sensitivity) == 9 and sum(r["gap"] > 0 for r in sensitivity) == 3
                      and sum(r["gap"] < 0 for r in sensitivity) == 3
                      and all(r["identical_histories"] for r in sensitivity if r["m_pct"] == r["d_pct"]))
    return result

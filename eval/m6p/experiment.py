"""Registered comparisons. No data or sampling inputs."""

from collections import Counter
from fractions import Fraction as F
from pathlib import Path

from .ballot import (EXITS, GRID, PAIRS, PEOPLE, RULES, S, SETS, accuracy, counts,
                     distribution, gap, inclusion, names, observe, rates, roster_weights, tv)
from .counts import sweep
from .independent import by_person, exposure, invert, marginal_terms

ROOT = Path(__file__).resolve().parent
CLAIMS = tuple(f"L{i}" for i in range(986, 994))


def check(ok, what):
    if not ok:
        raise ArithmeticError(what)


def fields(prefix, values):
    return {prefix + str(i): p for i, p in enumerate(values)}


def sign(x):
    return (x > 0) - (x < 0)


def triple(profile):
    return " ".join(map(str, profile))


def ratio(x, y):
    return x / y if y else "-"


def ballots(b, s, h, archive):
    """Check conditional laws by direct vote enumeration and by inversion."""
    conditionals = {}
    for r in RULES:
        rows = []
        for stay in SETS:
            law = distribution(stay, r, b, s, h)
            case = b, s, h, r, stay
            check(law == invert(stay, r, b, s, h), ("inversion", case))
            check(sum(law) == 1 and all(p >= 0 and (not p or not m & ~stay)
                                        for m, p in enumerate(law)), ("support", case))
            if stay.bit_count() >= 2:
                for i, p in rates(stay, r, b, s).items():
                    check(inclusion(law)[i] == p ** (stay.bit_count()-1), ("marginal", case, i))
            rows.append(law)
            archive.append(dict(b=b, s=s, h=h, rule=r, stay=stay, **fields("set", law)))
        conditionals[r] = tuple(rows)
    return conditionals


def fixed(b, s, h, cond, out, require):
    key = dict(b=b, s=s, h=h)
    laws = {r: cond[r][7] for r in RULES}
    sizes = {r: counts(p) for r, p in laws.items()}
    named = {r: names(p) for r, p in laws.items()}
    margins = {r: inclusion(p) for r, p in laws.items()}
    for r in RULES:
        zero, one, two, three = sizes[r]
        mean = one + 2*two + 3*three
        check(mean == sum(margins[r]), ("mean", key, r))
        base = distribution(7, r, b, s, F(0))
        change = counts(distribution(7, r, b, s, F(1)))[1] - counts(base)[1]
        require("L988", margins[r] == inclusion(base) and mean == sum(inclusion(base)),
                f"margins {b} {s} {h} {r}")
        if s and h == 1:
            require("L988", change < 0, f"b={b} s={s} {r} change={change}")
        out["fixed"].append(dict(**key, rule=r, empty=zero, one=one, many=two+three,
                                 mean=mean, **fields("inc", margins[r]),
                                 **fields("alone", named[r][1:]),
                                 **fields("given_one", [ratio(p, one) for p in named[r][1:]]),
                                 shared_minus_independent=change))
    for a, c in PAIRS:
        out["distances"].append(dict(**key, pair=a+c, sets=tv(laws[a], laws[c]),
                                     count=tv(sizes[a], sizes[c]), names=tv(named[a], named[c])))
    full, partial, count = (accuracy(v) for v in (laws, named, sizes))
    check(full >= max(partial, count), ("coarsening", key))
    out["accuracy"].append(dict(**key, sets=full, names=partial, count=count, gap=gap(margins)))
    if s:
        require("L987", len(set(laws.values())) == 4 and gap(margins) > 0
                and sizes["V"] == sizes["D"] == sizes["W"], f"b={b} s={s} h={h}")
        require("L989", full > partial >= count,
                f"b={b} s={s} h={h} sets={full} names={partial} count={count}")
    else:
        require("L987", len(set(laws.values())) == 1, f"control b={b} h={h}")


def after_exit(cond, profile, weights, terms, conditional_accuracy):
    """The joint law is weights[stay] * cond[rule][stay][target]."""
    laws = {r: observe(weights, cond[r]) for r in RULES}
    marg = {r: inclusion(laws[r]) for r in RULES}
    opportunity = exposure(profile)
    for i in PEOPLE:
        direct = sum(w for stay, w in enumerate(weights) if stay.bit_count() > 1 and stay >> i & 1)
        check(opportunity[i] == direct, "exposure")
    for r in RULES:
        check(sum(laws[r]) == 1 and marg[r] == by_person(profile, terms[r]), "exit marginal")
    # The roster has the same distribution for all rules, so the joint
    # accuracy is the weighted sum of the conditional accuracies.
    joint = sum(w*p for w, p in zip(weights, conditional_accuracy, strict=True))
    bare = accuracy(laws)
    no_vote = sum(weights[m] for m in (0, 1, 2, 4))
    zero, one, two, three = counts(laws["V"])
    check(no_vote <= zero, "non-ballot counted as vote")
    adjusted = tuple(ratio(p, q) for p, q in zip(marg["V"], opportunity, strict=True))
    disappearance = tuple(p + q for p, q in zip(marg["V"], profile, strict=True))
    raw = sign(marg["V"][0] - marg["V"][1])
    normalized = sign(adjusted[0] - adjusted[1]) if "-" not in adjusted[:2] else "-"
    mistaken = sign(disappearance[0] - disappearance[1])
    return dict(no_ballot=no_vote, voted_none=zero-no_vote, one=one, many=two+three,
                **fields("alone", names(laws["V"])[1:]), **fields("opp", opportunity),
                **fields("inc", marg["V"]), **fields("adj", adjusted),
                **fields("gone", disappearance), raw=raw, adjusted=normalized,
                mistaken=mistaken, D0=marg["D"][0], W0=marg["W"][0], A0=marg["A"][0],
                gap=gap(marg), joint=joint, bare=bare)


def exits(b, s, h, cond, out, require, examples, tally):
    terms = {r: marginal_terms(r, b, s) for r in RULES}
    conditional_accuracy = [accuracy({r: cond[r][m] for r in RULES}) for m in SETS]
    capped = []
    for index, profile in enumerate(EXITS):
        weights = roster_weights(profile)
        row = after_exit(cond, profile, weights, terms, conditional_accuracy)
        out["exits"].append(dict(b=b, s=s, h=h, profile=index, **row))
        if max(profile) <= F(1, 2):
            capped.append((profile, row))
        where = f"b={b} s={s} h={h} exits={triple(profile)}"
        t = tally[s]
        t["cases"] += 1
        t["opportunity"] += row["opp0"] > 0
        t["gap_positive"] += row["gap"] > 0
        t["joint_gain"] += row["joint"] > row["bare"]
        if not s:
            check(row["joint"] == row["bare"] == F(1, 4) and row["gap"] == 0, where)
            continue
        if row["opp0"]:
            require("L990", row["gap"] > 0, where)
        else:
            equal = all(not w or cond["V"][m] == cond["A"][m] for m, w in enumerate(weights))
            require("L990", equal, where)
        require("L992", row["joint"] >= row["bare"], where)
        if max(profile) < 1 and row["joint"] > row["bare"]:
            examples.setdefault("joint gain", out["exits"][-1])
        if max(profile) < 1:
            t["below_one"] += 1
            t["raw_negative"] += row["raw"] < 0
            t["adjusted_nonpositive"] += row["adjusted"] <= 0
            t["mistaken_flip"] += row["raw"] > 0 > row["mistaken"]
            require("L991", row["adjusted"] > 0, where)
            if row["raw"] < 0:
                examples.setdefault("raw reversal", out["exits"][-1])
            if row["adjusted"] <= 0:
                examples.setdefault("adjusted failure", out["exits"][-1])
            if row["raw"] > 0 > row["mistaken"]:
                examples.setdefault("exit miscoded", out["exits"][-1])

    check(len(capped) == 27, "capped profiles")
    low, left = min(capped, key=lambda item: item[1]["inc0"])
    best, right, rival = max(((row[r+"0"], e, r) for e, row in capped for r in "DWA"),
                             key=lambda item: item[0])
    delta = left["inc0"] - best
    out["uncertain"].append(dict(b=b, s=s, h=h, low=left["inc0"], high=best,
                                 gap=delta, V_exits=triple(low), rival=rival,
                                 rival_exits=triple(right)))


def evaluate():
    failures, examples = {}, {}

    def require(claim, ok, witness):
        if not ok:
            failures.setdefault(claim, witness)

    out = {name: [] for name in ("laws", "fixed", "distances", "accuracy", "exits", "uncertain")}
    out["histograms"], out["examples"] = sweep(require)
    out["profiles"] = [dict(profile=i, **fields("e", e), **fields("stay", roster_weights(e)))
                       for i, e in enumerate(EXITS)]
    tally = {s: Counter() for s in S}
    for b, s, h in GRID:
        cond = ballots(b, s, h, out["laws"])
        fixed(b, s, h, cond, out, require)
        exits(b, s, h, cond, out, require, examples, tally)
    require("L991", "raw reversal" in examples, "no raw reversal")
    for name in ("exit miscoded", "joint gain"):
        require("L992", name in examples, "no " + name)
    signs = {r["gap"] > 0 for r in out["uncertain"] if r["s"]}
    require("L993", True in signs, "no positive gap")
    require("L993", False in signs, "no nonpositive gap")
    out["witnesses"] = [dict(case=case, **row) for case, row in examples.items()]
    keys = ("cases", "opportunity", "gap_positive", "joint_gain", "below_one",
            "raw_negative", "adjusted_nonpositive", "mistaken_flip")
    out["exit_summary"] = [dict(s=s, **{k: tally[s][k] for k in keys}) for s in S if s]
    out["verdicts"] = [dict(claim=c, status="refuted" if c in failures else "reproduced",
                           first_failure=failures.get(c, "-")) for c in CLAIMS]
    return out

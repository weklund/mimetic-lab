#!/usr/bin/env python3
"""Score labeled Milestone 1 alternative ensembles. Not an official C-T2b judge.

Implements design-v0.md bars plus Lab scoring picks from PR #26 review 5878271329.
Reads compact JSON under eval/alternatives/results/. Writes scores.json there.
Refuses eval/traces/ and any official trace path.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

_HERE_IMPORT = Path(__file__).resolve().parent
if str(_HERE_IMPORT) not in sys.path:
    sys.path.insert(0, str(_HERE_IMPORT))

from run_alternatives import (
    IS_OFFICIAL,
    PUBLISHED_GAMMAS,
    SCHEMA,
    WIDE_GAMMAS,
    OfficialPathError,
    assert_safe_output_path,
    write_json,
)

PUBLISHED_COUNTS = {
    50: (0, 2, 18, 20, 20),
    100: (0, 0, 20, 20, 20),
    200: (0, 0, 20, 20, 20),
}
PUBLISHED_MEDIANS = {50: 88, 100: 98, 200: 102}
B2_PEAK_MODAL = 0.240
NS = (50, 100, 200)
MEDIAN_DECIMALS = 0

_HERE = Path(__file__).resolve().parent
_DEFAULT_RESULTS = _HERE / "results"


def consistent_with_printed(value, printed, decimals=MEDIAN_DECIMALS):
    """Rule A: |value - printed| <= half a unit in the last printed place, plus 1e-12."""
    if printed is None or value is None:
        return printed is None and value is None
    return abs(value - printed) <= 0.5 * 10.0 ** (-decimals) + 1e-12


def _rates_in_order(rate_by_gamma, gammas):
    return [float(rate_by_gamma[g]) for g in gammas]


def is_non_decreasing(rates) -> bool:
    return all(rates[i] <= rates[i + 1] + 1e-15 for i in range(len(rates) - 1))


def width_strictly_between(rates) -> int:
    return sum(1 for r in rates if 0.0 < r < 1.0)


def score_bar_a_per_n(rate_by_gamma, gammas=WIDE_GAMMAS) -> dict:
    """Per-N bar (a) on the wide sweep.

    Order:
    1. Non-monotone is its own outcome and is never a pass.
    2. If the lowest sweep point is not 0%, the outcome is INCONCLUSIVE, not a fail.
    3. If the low end is 0% and there is no 100% regime, the outcome is FAIL.
    4. Otherwise a boundary exists; width is recorded for the overall sharpening check.
    """
    rates = _rates_in_order(rate_by_gamma, gammas)
    low = rates[0]
    high = rates[-1]
    width = width_strictly_between(rates)
    monotone = is_non_decreasing(rates)
    has_zero_low = low == 0.0
    has_hundred = any(r == 1.0 for r in rates) and high == 1.0
    # High end reaches 100% at and above some higher value: once 100% appears it stays 100%
    # if the series is non-decreasing. Require the last point to be 100%.
    detail = {
        "rates": rates,
        "gammas": list(gammas),
        "low_rate": low,
        "high_rate": high,
        "width": width,
        "monotone": monotone,
        "has_zero_low": has_zero_low,
        "has_hundred_regime": bool(has_hundred),
    }
    if not monotone:
        return {**detail, "outcome": "NON_MONOTONE",
                "reason": "convergence rate is not non-decreasing in gamma"}
    if low > 0.0:
        return {**detail, "outcome": "INCONCLUSIVE",
                "reason": "bar (a) is inconclusive on this sweep at that N, not a fail"}
    if not has_hundred:
        return {**detail, "outcome": "FAIL",
                "reason": "low end is 0% and there is no 100% regime"}
    return {**detail, "outcome": "BOUNDARY",
            "reason": "low end is 0% and high end reaches 100% with non-decreasing rates"}


def score_bar_a(rates_by_n, gammas=WIDE_GAMMAS) -> dict:
    """Overall bar (a) with Lab picks 1 and 2 from PR #26 review 5878271329.

    Lab pick 1: PASS requires all three N to pass, with sharpening.
    Any INCONCLUSIVE N makes overall (a) INCONCLUSIVE, unless another N is a clean FAIL,
    in which case overall (a) is FAIL.
    If any N is NON_MONOTONE, report NON_MONOTONE plainly and do not score as PASS.

    Lab pick 2: a FAIL on (a) is any N where the low end is 0% and either there is no
    100% regime or the width at N = 100 or 200 exceeds the width at N = 50.
    """
    per_n = {int(n): score_bar_a_per_n(rates_by_n[n], gammas) for n in NS}
    widths = {n: per_n[n]["width"] for n in NS}
    outcomes = {n: per_n[n]["outcome"] for n in NS}

    clean_fail_ns = [n for n in NS if outcomes[n] == "FAIL"]
    # Sharpening fail is also a clean FAIL under Lab pick 2, once each N has a boundary.
    sharpening_ok = None
    sharpening_fail = False
    if all(outcomes[n] == "BOUNDARY" for n in NS):
        sharpening_ok = widths[100] <= widths[50] and widths[200] <= widths[50]
        if not sharpening_ok:
            sharpening_fail = True
            clean_fail_ns.append("sharpening")

    any_fail = bool(clean_fail_ns)
    any_non_monotone = any(outcomes[n] == "NON_MONOTONE" for n in NS)
    any_inconclusive = any(outcomes[n] == "INCONCLUSIVE" for n in NS)

    if any_fail:
        overall = "FAIL"
        reason = (
            "Lab pick 2: a FAIL on (a) is any N where the low end is 0% and either "
            "there is no 100% regime or the width at N = 100 or 200 exceeds the width at N = 50"
        )
        if sharpening_fail:
            reason = (
                "sharpening failed: width at N = 100 or N = 200 exceeds width at N = 50"
            )
    elif any_non_monotone:
        overall = "NON_MONOTONE"
        reason = "at least one N is NON_MONOTONE; not scored as PASS"
    elif any_inconclusive:
        overall = "INCONCLUSIVE"
        reason = (
            "Lab pick 1: any INCONCLUSIVE N makes overall (a) INCONCLUSIVE, "
            "unless another N is a clean FAIL"
        )
    elif all(outcomes[n] == "BOUNDARY" for n in NS) and sharpening_ok:
        overall = "PASS"
        reason = "all three N show a boundary and sharpening holds"
    else:
        overall = "FAIL"
        reason = "bar (a) conditions were not met"

    return {
        "bar": "a",
        "role": "uniqueness bar",
        "overall": overall,
        "reason": reason,
        "per_n": {str(n): per_n[n] for n in NS},
        "widths": {str(n): widths[n] for n in NS},
        "sharpening_ok": sharpening_ok,
        "lab_pick_1": (
            "PASS requires all three N to pass (with sharpening). Any INCONCLUSIVE N "
            "makes overall (a) INCONCLUSIVE, UNLESS another N is a clean FAIL, in which "
            "case overall (a) is FAIL. If any N is NON_MONOTONE, report NON_MONOTONE "
            "plainly and do not score as PASS."
        ),
        "lab_pick_2": (
            "A FAIL on (a) is any N where the low end is 0% and either there is no 100% "
            "regime or the width at N = 100 or 200 exceeds the width at N = 50."
        ),
    }


def score_bar_b_per_n(n, rate_by_gamma, gammas=PUBLISHED_GAMMAS) -> dict:
    rates = _rates_in_order(rate_by_gamma, gammas)
    g = list(gammas)
    monotone = is_non_decreasing(rates)
    r = {g[i]: rates[i] for i in range(len(g))}
    detail = {"rates": rates, "gammas": g, "monotone": monotone}
    if not monotone:
        return {**detail, "outcome": "NON_MONOTONE",
                "reason": "convergence rate is not non-decreasing across the published grid"}
    if r[1.01] != 0.0:
        return {**detail, "outcome": "FAIL", "reason": "rate at gamma <= 1.01 is not 0%"}
    if r[1.04] != 1.0 or r[1.05] != 1.0:
        return {**detail, "outcome": "FAIL", "reason": "rate at gamma >= 1.04 is not 100%"}
    if n == 50:
        fuzzy = (r[1.02] not in (0.0, 1.0)) and (r[1.03] not in (0.0, 1.0))
        ordered = r[1.03] >= r[1.02]
        if not fuzzy:
            return {**detail, "outcome": "FAIL",
                    "reason": "N = 50 requires a fuzzy interval at [1.02, 1.03]"}
        if not ordered:
            return {**detail, "outcome": "FAIL",
                    "reason": "N = 50 requires rate at 1.03 >= rate at 1.02"}
        return {**detail, "outcome": "PASS", "reason": "N = 50 fuzzy interval holds"}
    if r[1.02] != 0.0 or r[1.03] != 1.0:
        return {**detail, "outcome": "FAIL",
                "reason": f"N = {n} requires a step: 0% at 1.02 and 100% at 1.03"}
    return {**detail, "outcome": "PASS", "reason": f"N = {n} step holds"}


def score_bar_b(rates_by_n, gammas=PUBLISHED_GAMMAS) -> dict:
    per_n = {int(n): score_bar_b_per_n(n, rates_by_n[n], gammas) for n in NS}
    outcomes = [per_n[n]["outcome"] for n in NS]
    if any(o == "FAIL" for o in outcomes):
        overall = "FAIL"
        reason = "at least one N misses the published-grid location pattern"
    elif any(o == "NON_MONOTONE" for o in outcomes):
        overall = "NON_MONOTONE"
        reason = "non-monotone rate on the published grid; not scored as PASS"
    elif all(o == "PASS" for o in outcomes):
        overall = "PASS"
        reason = "published-grid location pattern holds at each N"
    else:
        overall = "FAIL"
        reason = "bar (b) conditions were not met"
    return {
        "bar": "b",
        "role": "secondary location match",
        "overall": overall,
        "reason": reason,
        "per_n": {str(n): per_n[n] for n in NS},
    }


def score_strict(counts_by_n, gammas=PUBLISHED_GAMMAS) -> dict:
    per_n = {}
    all_match = True
    for n in NS:
        got = tuple(int(counts_by_n[n][g]) for g in gammas)
        want = PUBLISHED_COUNTS[n]
        match = got == want
        all_match = all_match and match
        per_n[str(n)] = {
            "counts": list(got),
            "published": list(want),
            "match": match,
        }
    return {
        "bar": "strict",
        "role": "exact published Table 2b counts, under bar (b)",
        "overall": "PASS" if all_match else "FAIL",
        "per_n": per_n,
        "published": {
            "N50": [0, 2, 18, 20, 20],
            "N100": [0, 0, 20, 20, 20],
            "N200": [0, 0, 20, 20, 20],
        },
    }


def rates_and_counts_from_ensemble(payload) -> tuple:
    rates = {n: {} for n in NS}
    counts = {n: {} for n in NS}
    medians = {n: {} for n in NS}
    d4 = {n: {} for n in NS}
    for cell in payload["cells"]:
        n = int(cell["N"])
        g = float(cell["gamma"])
        rates[n][g] = float(cell["convergence_rate"])
        counts[n][g] = int(cell["converged_count"])
        medians[n][g] = cell.get("median_t95_converged")
        d4[n][g] = {
            "peak_modal_mean": cell["peak_modal_mean"],
            "peak_modal_sd": cell["peak_modal_sd"],
            "final_modal_mean": cell["final_modal_mean"],
            "final_modal_sd": cell["final_modal_sd"],
            "peak_gini": None,
            "converged_count": cell["converged_count"],
            "convergence_rate": cell["convergence_rate"],
            "median_t95_converged": cell.get("median_t95_converged"),
            "n_converged": cell["converged_count"],
        }
    return rates, counts, medians, d4


def secondary_t95(medians) -> dict:
    out = {}
    for n in NS:
        med = medians[n].get(1.05)
        published = PUBLISHED_MEDIANS[n]
        n_conv = None
        out[str(n)] = {
            "median_t95": med,
            "published": published,
            "rule_a_match": consistent_with_printed(med, published, MEDIAN_DECIMALS),
            "note": (
                "Secondary check. Alternative 1 gamma is count-convexity, not hostility "
                "salience, so a match or miss carries little weight."
            ),
        }
    return out


def score_ensemble(payload) -> dict:
    ensemble = payload["ensemble"]
    rates, counts, medians, d4 = rates_and_counts_from_ensemble(payload)
    result = {
        "schema": SCHEMA,
        "is_official": IS_OFFICIAL,
        "ensemble": ensemble,
        "alternative_id": payload.get("alternative_id"),
        "formalization_delta": payload.get("formalization_delta"),
        "label": payload.get("label"),
        "d4": {str(n): {str(g): d4[n][g] for g in d4[n]} for n in NS},
        "secondary_t95_gamma_1_05": secondary_t95(medians),
    }
    # Fill converged counts into the secondary block.
    for n in NS:
        cell_105 = next(
            (c for c in payload["cells"] if c["N"] == n and abs(c["gamma"] - 1.05) < 1e-12),
            None,
        )
        if cell_105 is not None:
            result["secondary_t95_gamma_1_05"][str(n)]["n_converged"] = cell_105["converged_count"]
            result["secondary_t95_gamma_1_05"][str(n)]["n_seeds"] = cell_105["n_seeds"]

    scored_on = payload.get("scored_on") or []
    if "bar_a" in scored_on:
        result["bar_a"] = score_bar_a(rates, WIDE_GAMMAS)
    if "bar_b" in scored_on:
        result["bar_b"] = score_bar_b(rates, PUBLISHED_GAMMAS)
    if "strict" in scored_on:
        result["strict"] = score_strict(counts, PUBLISHED_GAMMAS)
    if ensemble == "alt-linear-herding-v0":
        rows = []
        for n in NS:
            cell = next(c for c in payload["cells"] if c["N"] == n)
            rows.append({
                "N": n,
                "converged_count": cell["converged_count"],
                "n_seeds": cell["n_seeds"],
                "convergence_rate": cell["convergence_rate"],
                "peak_modal_mean": cell["peak_modal_mean"],
                "peak_modal_sd": cell["peak_modal_sd"],
                "b2_published_peak_modal": B2_PEAK_MODAL,
                "peak_modal_minus_b2": cell["peak_modal_mean"] - B2_PEAK_MODAL,
            })
        result["alternative_3"] = {
            "note": (
                "gamma = 1.00 slice of alt-herding-wide-v0, not a second independent test. "
                "Not scored on bar (a) or bar (b). A D2 pass at 800 steps is a run-length "
                "result under noise."
            ),
            "cells": rows,
        }
    if ensemble == "alt-random-v0":
        result["bar_a"] = {
            "overall": "N/A",
            "reason": (
                "Random targeting has no gamma and no wide sweep. Bar (a) is not scored. "
                "A fail of the published-grid bars is the expected weak control outcome."
            ),
        }
    return result


def load_json(path: Path) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def parse_args(argv=None):
    p = argparse.ArgumentParser(
        description="Score labeled alternative ensembles (not official C-T2b)."
    )
    p.add_argument("--results-dir", default=str(_DEFAULT_RESULTS))
    p.add_argument("--out", default=None, help="scores.json path")
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    results_dir = assert_safe_output_path(args.results_dir)
    out_path = Path(args.out) if args.out else results_dir / "scores.json"
    assert_safe_output_path(out_path)

    ensembles = [
        "alt-herding-v0",
        "alt-herding-wide-v0",
        "alt-herding-global-v0",
        "alt-herding-global-wide-v0",
        "alt-random-v0",
        "alt-linear-herding-v0",
    ]
    scored = {}
    for name in ensembles:
        path = results_dir / f"{name}.json"
        if not path.is_file():
            print(f"missing {path}", file=sys.stderr)
            return 1
        scored[name] = score_ensemble(load_json(path))

    payload = {
        "schema": SCHEMA,
        "is_official": IS_OFFICIAL,
        "alternative_id": "milestone-1-boundary-alternatives-v0-scores",
        "formalization_delta": (
            "Scores for labeled Milestone 1 alternatives. Not an official C-T2b verdict."
        ),
        "not_official_c_t2b": True,
        "contract_version": None,
        "design": "eval/alternatives/design-v0.md",
        "lab_scoring_picks": "PR #26 review 5878271329",
        "ensembles": scored,
        "primary_uniqueness": {
            "ensemble": "alt-herding-wide-v0",
            "bar_a": scored["alt-herding-wide-v0"].get("bar_a", {}).get("overall"),
        },
        "primary_location": {
            "ensemble": "alt-herding-v0",
            "bar_b": scored["alt-herding-v0"].get("bar_b", {}).get("overall"),
            "strict": scored["alt-herding-v0"].get("strict", {}).get("overall"),
        },
        "note": (
            "Labeled extension scores. Official C-T2b sign-off still awaits Wes's two "
            "adoption comments on PR #42 and PR #46. This is not an official verdict."
        ),
    }
    write_json(out_path, payload)
    print(f"wrote {out_path}")
    for name, block in scored.items():
        bits = [name]
        if "bar_a" in block:
            bits.append(f"bar_a={block['bar_a']['overall']}")
        if "bar_b" in block:
            bits.append(f"bar_b={block['bar_b']['overall']}")
        if "strict" in block:
            bits.append(f"strict={block['strict']['overall']}")
        print(" ".join(bits))
    return 0


if __name__ == "__main__":
    # Allow `python3 eval/alternatives/score_alternatives.py` from repo root.
    sys.path.insert(0, str(_HERE))
    raise SystemExit(main())

#!/usr/bin/env python3
"""Official C-T2b judge: Black 2026 Table 2b (phase boundary at N = 50, 100, 200).

Contract: eval/contract.md, C-T2b, Incomplete trials, rule A. Scores ONLY from trial JSON
files, manifest.json, SHA256SUMS and the unmodified script's saved stdout. Deterministic,
no network. Does not modify traces.

A cell is one (N, gamma) pair with 20 seeds; there are 15. Cell verdicts:
  INCOMPLETE  some seed is incomplete after the allowed labeled rerun. No count, no verdict.
  FAIL        a complete cell misses its published count (or median at gamma 1.05, rule A),
              or the cell has a structural problem (missing seeds, bad trace, rerun misuse).
  PASS        otherwise.
Overall: FAIL if any cell is FAIL or the ensemble has a structural problem (FAIL beats
INCOMPLETE, always); else INCOMPLETE if any cell is INCOMPLETE; else PASS.

A trial is complete iff timed_out is false and steps_completed == n_steps_planned. A seed
that completes without converging is a normal outcome (not converged), never incomplete.

Fails closed: any malformed input or internal error is a FAIL, and the result is written
atomically so an earlier PASS cannot survive.

Usage:
    python3 judge_table2b.py [TRACE_DIR] [OUT_JSON]

Exit status: 0 PASS, 1 FAIL, 2 INCOMPLETE.
"""
import hashlib
import json
import os
import re
import sys
from dataclasses import dataclass, field

import numpy as np

import judge_table2 as T2
from judge_common import check_v022_required_fields
from judge_table2 import (PINNED_SHA, SERIES_1D, SERIES_NESTED, _display_path, _is_int, _is_num,
                          check_series, clopper_pearson, consistent_with_printed, load_json_strict,
                          read_bytes, time_to_95, write_result_atomic)

JUDGE_VERSION = "0.1.1"
CONTRACT = "eval contract v0.2.2 with the 2026-12-07 B1 decisions, C-T2b"
ACCEPTED_TRACE_VERSIONS = ("0.2", "0.2.1", "0.2.2")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.abspath(os.path.join(_HERE, "..", ".."))
_DEFAULT_TRACES = os.path.join(_REPO, "eval", "traces", "v0.2", "table2b")
_DEFAULT_OUT = os.path.join(_HERE, "table2b-result.json")

NS = (50, 100, 200)
GAMMAS = (1.01, 1.02, 1.03, 1.04, 1.05)
SEEDS = tuple(42 + r * 1000 for r in range(20))
N_STEPS = 800
# k = max(6, min(int(N*0.12), 20)) forced even (contract C-T2b; reproduce_table_2b.py at the pinned SHA).
K_BY_N = {50: 6, 100: 12, 200: 20}
# Published Table 2b: (N, gamma) -> (converged count out of 20, median t95 or None).
# Counts: contract C-T2b ("N=50: 0% at 1.01, 10% (2/20) at 1.02, 90% (18/20) at 1.03, 100% at >= 1.04;
# N=100 and N=200: 0% at <= 1.02, 100% at >= 1.03"), which eval/traces/v0.2/table2b/manifest.json
# cells[].claimed_k repeats and the saved script stdout prints. Medians: contract C-T2b, published
# median t95 at gamma 1.05 only (88, 98, 102). The paper prints no median at other gammas.
PUB = {
    (50, 1.01): (0, None), (50, 1.02): (2, None), (50, 1.03): (18, None), (50, 1.04): (20, None), (50, 1.05): (20, 88),
    (100, 1.01): (0, None), (100, 1.02): (0, None), (100, 1.03): (20, None), (100, 1.04): (20, None), (100, 1.05): (20, 98),
    (200, 1.01): (0, None), (200, 1.02): (0, None), (200, 1.03): (20, None), (200, 1.04): (20, None), (200, 1.05): (20, 102),
}
MEDIAN_DECIMALS = 0  # the published median is an integer

# Issue codes that do not make the result FAIL by themselves: they leave a seed incomplete.
NON_FATAL = {"v022.incomplete", "v022.determinism"}
ISSUE_CODES = {
    "fatal": "The judge could not run (missing file, unreadable input, internal error).",
    "manifest.field": "A manifest field is missing or wrong (contract version, source SHA, cells, trial_ids).",
    "ensemble.trial_files": "Trial files on disk do not match manifest.trial_ids.",
    "ensemble.seeds": "A cell does not have exactly the official seeds as non-rerun trials.",
    "trial.json": "A trial file is not strict JSON (NaN, Infinity, or an overflowing literal).",
    "trial.metadata": "A trial metadata field is missing or differs from the C-T2b configuration.",
    "archive.hash": "SHA256SUMS does not match the files on disk, or does not cover them.",
    "script.stdout": "The saved script stdout is unreadable or lacks a printed row for a compared cell.",
    "script.row": "A row of the unmodified script's printed table differs from the judge's recomputation.",
    "D2.t95_series": "t95 from recomputed agreement differs from t95 of the recorded series (D2).",
    "v022.incomplete": "A seed is incomplete (timed_out or steps_completed != n_steps_planned) after the allowed rerun.",
    "v022.rerun_invalid": "A labeled rerun targets a complete trial, has no original, or names the wrong original.",
    "v022.determinism": "The incomplete trial's per-step arrays are not the prefix of the rerun's.",
}
for _code, _text in T2.ISSUE_CODES.items():
    ISSUE_CODES.setdefault(_code, _text)

DETERMINISM_KEYS = SERIES_1D + SERIES_NESTED
STDOUT_ROW = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\d\.\d{2})\s+(\d+)%\s+(\S+)\s*$")


@dataclass(frozen=True)
class Table2bSpec:
    """What one Table 2b ensemble must look like. TABLE2B is the official instance."""
    ns: tuple = NS
    gammas: tuple = GAMMAS
    seeds: tuple = SEEDS
    n_steps: int = N_STEPS
    k_by_n: dict = field(default_factory=lambda: dict(K_BY_N))
    pub: dict = field(default_factory=lambda: dict(PUB))
    trial_id_format: str = "table2b-g{gamma:.2f}-N{n_agents}-vAC-s{seed}"
    rerun_suffix: str = "-rerun"  # export_v02.py: <trial_id>-rerun, with rerun_of = <trial_id>

    @property
    def cells(self):
        return [(n, g) for n in self.ns for g in self.gammas]

    @property
    def n_cells(self):
        return len(self.ns) * len(self.gammas)

    def trial_id(self, n_agents, gamma, seed, rerun=False):
        base = self.trial_id_format.format(gamma=gamma, n_agents=n_agents, seed=seed)
        return base + self.rerun_suffix if rerun else base

    def expect(self, n_agents):
        """Trial metadata that must match exactly. timed_out and steps_completed are judged separately."""
        return dict(
            ensemble_id="table2b", script="reproduce_table_2b.py", source_sha=PINNED_SHA, draft="18",
            variant="AC", source_mode="object", spread_mode="attention", N=n_agents, k=self.k_by_n[n_agents],
            rewire_prob=0.15, alpha=0.15, aggression_decay=0.03, expulsion_mode="none",
            expulsion_threshold=None, n_steps_planned=self.n_steps, viability=None, viability_D7_paper=None,
            expulsion_events=[], catharsis_events=[])


TABLE2B = Table2bSpec()


def issue(code, detail, where=None, t=None):
    assert code in ISSUE_CODES, code
    return dict(code=code, where=where, t=t, detail=detail)


def is_fatal(i):
    return i["code"] not in NON_FATAL


# ---------------------------------------------------------------- per-trial

def check_metadata(tr, stem, spec):
    """Trial metadata against the spec. Returns issues. `stem` is the file name without .json."""
    out = []

    def bad(detail):
        out.append(issue("trial.metadata", detail, stem))

    if not isinstance(tr, dict):
        bad("trial is not a JSON object")
        return out
    if tr.get("trial_id") != stem:
        bad(f"trial_id {tr.get('trial_id')!r} != filename")
    version = tr.get("contract_version")
    if version not in ACCEPTED_TRACE_VERSIONS:
        bad(f"contract_version={version!r} not in {ACCEPTED_TRACE_VERSIONS}")
    if version == "0.2.2":
        for i in _v022_fields(tr, stem):
            out.append(i)
    elif tr.get("rerun_of") is not None:
        bad("a labeled rerun requires contract_version 0.2.2 (timeout_seconds, host, rerun_of)")
    n_agents = tr.get("N")
    if not _is_int(n_agents) or n_agents not in spec.ns:
        bad(f"N {n_agents!r} not in {spec.ns}")
        return out
    for key, val in spec.expect(n_agents).items():
        if key not in tr:
            bad(f"missing key {key}")
        elif tr[key] != val or (isinstance(val, bool) != isinstance(tr[key], bool)):
            bad(f"{key}={tr[key]!r} expected {val!r}")
    if not isinstance(tr.get("timed_out"), bool):
        bad(f"timed_out={tr.get('timed_out')!r} is not a boolean")
    if not _is_int(tr.get("steps_completed")):
        bad(f"steps_completed={tr.get('steps_completed')!r} is not an integer")
    gamma, seed = tr.get("gamma"), tr.get("seed")
    g_ok = _is_num(gamma) and gamma in spec.gammas
    s_ok = _is_int(seed) and seed in spec.seeds
    if not g_ok:
        bad(f"gamma {gamma!r} not in grid")
    if not s_ok:
        bad(f"seed {seed!r} not in the official seeds")
    if g_ok and s_ok:
        rerun = tr.get("rerun_of") is not None
        want = spec.trial_id(n_agents, gamma, seed, rerun)
        if tr.get("trial_id") != want:
            bad(f"trial_id does not follow {want}")
        if rerun and tr["rerun_of"] != spec.trial_id(n_agents, gamma, seed):
            bad(f"rerun_of={tr['rerun_of']!r} is not this seed's original trial id")
    return out


def _v022_fields(tr, stem):
    found = []
    check_v022_required_fields(tr, found, where=stem)
    return found


def is_complete(tr):
    """Contract: complete iff timed_out is false and steps_completed == n_steps_planned."""
    return tr.get("timed_out") is False and tr.get("steps_completed") == tr.get("n_steps_planned")


def validate_complete_trial(tr, stem, spec):
    """Series checks for a complete trial. Returns (issues, t95 or None, ok)."""
    n_agents = tr["N"]
    s_issues, recomputed, _ = check_series(tr.get("series"), spec.n_steps, n_agents, where=stem)
    out = list(s_issues)
    if recomputed is None:
        return out, None, False
    s = tr["series"]
    if any(n != n_agents for n in s["n_alive"]):
        out.append(issue("ids.alive_count", f"n_alive != {n_agents} somewhere (no-expulsion run)", stem))
    t95 = time_to_95(recomputed)
    if t95 != time_to_95(s["modal_agreement"]):
        out.append(issue("D2.t95_series", "t95 from recomputed agreement != t95 of the recorded series", stem))
    return out, t95, not out


def prefix_matches(incomplete, rerun):
    """Contract determinism check: the incomplete run's per-step arrays equal the first
    steps_completed steps of the completed rerun. Returns the keys that differ."""
    n = incomplete.get("steps_completed")
    a, b = incomplete.get("series"), rerun.get("series")
    if not _is_int(n) or not isinstance(a, dict) or not isinstance(b, dict):
        return ["series"]
    diff = []
    for key in DETERMINISM_KEYS:
        x, y = a.get(key), b.get(key)
        if not isinstance(x, list) or not isinstance(y, list) or len(x) < n or len(y) < n or x[:n] != y[:n]:
            diff.append(key)
    return diff


# ---------------------------------------------------------------- seeds and cells

def resolve_seed(stems, trials, trial_info, spec):
    """One seed's outcome from its trials. Returns (outcome, issues).

    outcome: status "complete" | "incomplete" | "invalid", trial_id of the official trial, t95
    (None means complete and not converged), rerun_used.
    """
    issues = []
    originals = [s for s in stems if trials[s].get("rerun_of") is None]
    reruns = [s for s in stems if trials[s].get("rerun_of") is not None]
    # A second labeled rerun cannot be a file of its own: a rerun's id is fixed (<trial_id>-rerun), so any other
    # name fails check_metadata (trial.metadata) before it reaches this function.
    if len(originals) != 1:
        issues.append(issue("ensemble.seeds", f"{len(originals)} non-rerun trials for one seed; exactly 1 required",
                            (originals or reruns)[0]))
        return dict(status="invalid", trial_id=None, t95=None, rerun_used=False), issues
    orig = originals[0]
    if is_complete(trials[orig]):
        if reruns:
            issues.append(issue("v022.rerun_invalid", f"rerun {reruns[0]} targets complete trial {orig}", reruns[0]))
            return dict(status="invalid", trial_id=orig, t95=None, rerun_used=False), issues
        return _complete_outcome(orig, trial_info, False), issues
    # The original is incomplete.
    if not reruns:
        issues.append(issue("v022.incomplete", f"{orig} is incomplete and has no labeled rerun", orig))
        return dict(status="incomplete", trial_id=orig, t95=None, rerun_used=False), issues
    rerun = reruns[0]
    if trials[rerun]["rerun_of"] != orig:
        issues.append(issue("v022.rerun_invalid", f"{rerun} names {trials[rerun]['rerun_of']!r}, not {orig}", rerun))
        return dict(status="invalid", trial_id=orig, t95=None, rerun_used=False), issues
    if not is_complete(trials[rerun]):
        issues.append(issue("v022.incomplete", f"{orig} and its labeled rerun {rerun} are both incomplete", rerun))
        return dict(status="incomplete", trial_id=orig, t95=None, rerun_used=True), issues
    diff = prefix_matches(trials[orig], trials[rerun])
    if diff:
        issues.append(issue("v022.determinism", f"{orig} is not the prefix of {rerun}: {diff}", rerun))
        issues.append(issue("v022.incomplete", f"{orig} stays incomplete: the rerun is not its completion", orig))
        return dict(status="incomplete", trial_id=orig, t95=None, rerun_used=True), issues
    return _complete_outcome(rerun, trial_info, True), issues


def _complete_outcome(stem, trial_info, rerun_used):
    ok, t95 = trial_info[stem]
    return dict(status="complete" if ok else "invalid", trial_id=stem, t95=t95 if ok else None, rerun_used=rerun_used)


def median_text(conv):
    """What reproduce_table_2b.py prints at the pinned SHA: f"{np.median(converged):.0f}" or "--"."""
    return f"{np.median(conv):.0f}" if conv else "--"


def score_cell(n_agents, gamma, outcomes, spec, structural=False):
    """Verdict for one cell from its per-seed outcomes (dicts from resolve_seed).

    PASS / FAIL / INCOMPLETE. `structural` marks a cell with a fatal issue: it cannot PASS and an
    incomplete seed cannot turn it into INCOMPLETE.
    """
    pub_k, pub_med = spec.pub[(n_agents, gamma)]
    seeds_ok = len(outcomes) == len(spec.seeds)
    incomplete = sorted(s for s, o in outcomes.items() if o["status"] == "incomplete")
    invalid = sorted(s for s, o in outcomes.items() if o["status"] == "invalid")
    cell = dict(N=n_agents, gamma=gamma, n=len(spec.seeds), published_k=pub_k, published_med_t95=pub_med,
                n_complete=sum(o["status"] == "complete" for o in outcomes.values()),
                incomplete_seeds=incomplete, invalid_seeds=invalid,
                reruns_used=sorted(s for s, o in outcomes.items() if o["rerun_used"]),
                k=None, k_match=None, median_t95_np=None, median_t95_script_text=None,
                median_t95_consistent_with_paper=None, clopper_pearson_95=None, script_row_diff=None)
    if structural or invalid or not seeds_ok:
        cell["verdict"] = "FAIL"
        cell["verdict_reason"] = "structural problem in this cell (see issues)"
    elif incomplete:
        cell["verdict"] = "INCOMPLETE"
        cell["verdict_reason"] = f"seeds {incomplete} are incomplete after the allowed rerun; no count, no verdict"
    else:
        conv = sorted(o["t95"] for o in outcomes.values() if o["t95"] is not None)
        k = len(conv)
        med = float(np.median(conv)) if conv else None
        cell.update(k=k, k_match=(k == pub_k), median_t95_np=med, median_t95_script_text=median_text(conv),
                    clopper_pearson_95=clopper_pearson(k, len(spec.seeds)))
        # The published median exists only at gamma 1.05. Rule A: an exact half unit matches both neighbors.
        if pub_med is not None:
            cell["median_t95_consistent_with_paper"] = consistent_with_printed(med, pub_med, MEDIAN_DECIMALS)
        ok = cell["k_match"] and cell["median_t95_consistent_with_paper"] is not False
        cell["verdict"] = "PASS" if ok else "FAIL"
        cell["verdict_reason"] = ("converged count and median match the published values" if ok else
                                  f"k={k} vs published {pub_k}" + (
                                      "" if cell["median_t95_consistent_with_paper"] is not False else
                                      f"; median {med} not consistent with published {pub_med} under rule A"))
    cell["per_seed"] = [dict(seed=s, **{key: o[key] for key in ("status", "trial_id", "t95", "rerun_used")})
                        for s, o in sorted(outcomes.items())]
    return cell



def rule_a_half_unit_notes(cells, spec):
    """Report when a published median PASSes only because rule A accepts an exact half unit.

    An exact half unit is the only place rule A loosens a single rounding rule: the reproduced
    median sits halfway between two neighboring printed integers, so it matches both of them.
    Black's script prints f"{np.median(converged):.0f}" at the pinned SHA, which is half-even,
    so 98.5 prints as 98 and 102.5 prints as 102, as in the paper's Table 2b. The judge also
    accepts those medians for the printed 98 and 102 through rule A's half-unit clause. Known
    mismatch 3 shows the same half-even behavior for Table 2 only.
    """
    notes = []
    for c in cells:
        pub = c.get("published_med_t95")
        med = c.get("median_t95_np")
        if c.get("verdict") != "PASS" or pub is None or med is None:
            continue
        if abs(med - pub) == 0.5 and c.get("median_t95_consistent_with_paper") is True:
            notes.append(dict(
                kind="rule_a_half_unit",
                N=c["N"], gamma=c["gamma"],
                reproduced_median=med,
                published_median=pub,
                script_text=c.get("median_t95_script_text"),
                detail=(
                    f"N={c['N']} gamma={c['gamma']}: {med} is an exact half unit from {pub}. "
                    f"It matches {pub} under round-half-even, which is what Black's Table 2b script "
                    f"prints (f\"{{np.median(converged):.0f}}\" at the pinned SHA), and the paper's Table 2b "
                    f"integer {pub} agrees with that. The same holds for Table 2 (known mismatch 3). "
                    f"It also passes under rule A's half-unit acceptance. "
                    f"It would not match under round-half-up. Rule A was written after the C-T2 run "
                    f"(v0.2.1, 2026-11-11), before C-T2b was scored, and is formally adopted in PR #42, "
                    f"after C-T2b results were seen."
                ),
            ))
    return notes


def overall_verdict(cell_verdicts, ensemble_fatal):
    """FAIL beats INCOMPLETE, always. PASS only when every cell PASSes and nothing is wrong."""
    if ensemble_fatal or "FAIL" in cell_verdicts:
        return "FAIL"
    if "INCOMPLETE" in cell_verdicts:
        return "INCOMPLETE"
    return "PASS" if cell_verdicts and all(v == "PASS" for v in cell_verdicts) else "FAIL"


# ---------------------------------------------------------------- stdout and hashes

def parse_stdout(text):
    """Rows of reproduce_table_2b.py's printed table, keyed by (N, k, printed gamma)."""
    rows = {}
    for line in text.splitlines():
        m = STDOUT_ROW.match(line)
        if m:
            n, k, g, pct, med = m.groups()
            rows[(int(n), int(k), g)] = dict(conv_pct=pct, med_t95=med)
    return rows


def check_hashes(trace_dir, files, issues):
    """Verify SHA256SUMS covers and matches manifest.json, script_stdout.txt (if present) and every trial.
    Returns the list of reasons the verdict is provisional."""
    path = os.path.join(trace_dir, "SHA256SUMS")
    if not os.path.isfile(path):
        return ["SHA256SUMS is missing: archived files are not checked against recorded hashes."]
    listed = {}
    for line in read_bytes(path).decode("utf-8").splitlines():
        parts = line.split(None, 1)
        if len(parts) == 2:
            listed[parts[1].strip().lstrip("*")] = parts[0]
    required = ["manifest.json"] + [f"trials/{f}" for f in files]
    if os.path.isfile(os.path.join(trace_dir, "script_stdout.txt")):
        required.append("script_stdout.txt")
    for rel in required:
        if rel not in listed:
            issues.append(issue("archive.hash", f"{rel} is not listed in SHA256SUMS"))
    for rel, digest in sorted(listed.items()):
        full = os.path.normpath(os.path.join(trace_dir, rel))
        if not full.startswith(os.path.normpath(trace_dir) + os.sep) or not os.path.isfile(full):
            issues.append(issue("archive.hash", f"{rel} is listed in SHA256SUMS but missing"))
        elif hashlib.sha256(read_bytes(full)).hexdigest() != digest:
            issues.append(issue("archive.hash", f"{rel} differs from SHA256SUMS"))
    return []


# ---------------------------------------------------------------- judge

def judge(trace_dir, spec=TABLE2B):
    issues, provisional = [], []
    man = load_json_strict(read_bytes(os.path.join(trace_dir, "manifest.json")))
    if not isinstance(man, dict):
        raise ValueError("manifest.json is not a JSON object")
    if man.get("contract_version") not in ACCEPTED_TRACE_VERSIONS:
        issues.append(issue("manifest.field", f"contract_version={man.get('contract_version')!r}"))
    if man.get("source_sha") != PINNED_SHA:
        issues.append(issue("manifest.field", f"source_sha={man.get('source_sha')!r}"))
    if man.get("ensemble_id") != "table2b":
        issues.append(issue("manifest.field", f"ensemble_id={man.get('ensemble_id')!r}"))
    mcells = man.get("cells")
    if not isinstance(mcells, list) or len(mcells) != spec.n_cells:
        issues.append(issue("manifest.field", f"cells must list {spec.n_cells} published cells"))
    else:
        for c in mcells:  # the manifest's claimed values must be the spec's published values
            key = (c.get("N"), c.get("gamma")) if isinstance(c, dict) else None
            if key not in spec.pub:
                issues.append(issue("manifest.field", f"manifest cell {key} is not a published cell"))
            elif (c.get("claimed_k"), c.get("claimed_median_t95")) != spec.pub[key]:
                issues.append(issue("manifest.field", f"manifest cell {key} claims {(c.get('claimed_k'), c.get('claimed_median_t95'))}, "
                                                      f"the published values are {spec.pub[key]}"))
    tdir = os.path.join(trace_dir, "trials")
    files = sorted(f for f in os.listdir(tdir) if f.endswith(".json"))
    ids = man.get("trial_ids")
    if not isinstance(ids, list) or set(map(str, ids)) != {f[:-5] for f in files} or len(ids) != len(files):
        issues.append(issue("ensemble.trial_files", "manifest.trial_ids != trial files on disk"))
    provisional += check_hashes(trace_dir, files, issues)

    trials, trial_info, sha256, buckets = {}, {}, {}, {}
    for f in files:
        stem = f[:-5]
        raw = read_bytes(os.path.join(tdir, f))
        sha256[f] = hashlib.sha256(raw).hexdigest()
        try:
            tr = load_json_strict(raw)
        except ValueError as exc:
            issues.append(issue("trial.json", str(exc), stem))
            continue
        meta = check_metadata(tr, stem, spec)
        issues.extend(meta)
        if meta:
            continue  # the trial cannot be attributed to a seed; its cell fails on seeds below
        trials[stem] = tr
        buckets.setdefault((tr["N"], tr["gamma"], tr["seed"]), []).append(stem)
        if is_complete(tr):
            s_issues, t95, ok = validate_complete_trial(tr, stem, spec)
            issues.extend(s_issues)
            trial_info[stem] = (ok, t95)

    cells, cell_fatal = [], {}
    for (n_agents, gamma) in spec.cells:
        outcomes, structural = {}, False
        for seed in spec.seeds:
            stems = sorted(buckets.get((n_agents, gamma, seed), []))
            if not stems:
                issues.append(issue("ensemble.seeds", f"cell N={n_agents} gamma={gamma}: no trial for seed {seed}"))
                structural = True
                continue
            outcome, seed_issues = resolve_seed(stems, trials, trial_info, spec)
            issues.extend(seed_issues)
            structural = structural or any(is_fatal(i) for i in seed_issues)
            outcomes[seed] = outcome
        # Series problems of a trial in this cell make the cell structural too.
        cell_prefix = (f"table2b-g{gamma:.2f}-N{n_agents}-")
        structural = structural or any(is_fatal(i) and (i["where"] or "").startswith(cell_prefix) for i in issues)
        cells.append(score_cell(n_agents, gamma, outcomes, spec, structural))

    script_rows = None
    stdout_path = os.path.join(trace_dir, "script_stdout.txt")
    if os.path.isfile(stdout_path):
        script_rows = parse_stdout(read_bytes(stdout_path).decode("utf-8", errors="replace"))
    else:
        provisional.append("script_stdout.txt is missing: the recomputation was not compared with the script's printed table.")
    if script_rows is not None:
        for c in cells:
            if c["k"] is None:
                c["script_row_diff"] = "not compared: cell has an incomplete or invalid seed"
                continue
            if c["reruns_used"]:
                c["script_row_diff"] = "not compared: cell uses a labeled rerun"
                continue
            row = script_rows.get((c["N"], spec.k_by_n[c["N"]], f"{c['gamma']:.2f}"))
            if row is None:
                issues.append(issue("script.stdout", f"no printed row for N={c['N']} gamma={c['gamma']}"))
                c["script_row_diff"] = "no printed row"
                continue
            want = dict(conv_pct=f"{c['k'] / c['n'] * 100:.0f}", med_t95=c["median_t95_script_text"])
            diff = {key: dict(script=row[key], judge=want[key]) for key in want if row[key] != want[key]}
            c["script_row_diff"] = diff
            if diff:
                issues.append(issue("script.row", f"N={c['N']} gamma={c['gamma']}: {diff}"))
                c["verdict"], c["verdict_reason"] = "FAIL", "printed script row differs from the recomputation"

    fatal = [i for i in issues if is_fatal(i)]
    verdict = overall_verdict([c["verdict"] for c in cells], bool(fatal))
    return dict(
        judge="judge_table2b.py", judge_version=JUDGE_VERSION, contract=CONTRACT,
        trace_dir=_display_path(trace_dir), pinned_sha=PINNED_SHA, manifest_sha=man.get("source_sha"),
        n_trials=len(files), verdict=verdict, provisional=provisional,
        counts={v: sum(c["verdict"] == v for c in cells) for v in ("PASS", "FAIL", "INCOMPLETE")},
        statement=("A C-T2b PASS is a judgment that Black's model at the pinned SHA reproduces the published Table 2b "
                   "counts. It is not a claim about Girard."),
        verdict_basis=("Cell: PASS, FAIL or INCOMPLETE vs the published count (and the gamma 1.05 median under rule A). "
                       "Overall: FAIL beats INCOMPLETE; PASS only if all cells PASS."),
        notes=rule_a_half_unit_notes(cells, spec),
        cells=cells, issues=issues, trial_file_sha256=sha256)


def failure_result(trace_dir, reason):
    return dict(judge="judge_table2b.py", judge_version=JUDGE_VERSION, contract=CONTRACT,
                trace_dir=_display_path(trace_dir), verdict="FAIL", provisional=[],
                fatal_error=reason, issues=[issue("fatal", reason)])


def print_summary(result):
    print(f"verdict={result['verdict']} provisional={result.get('provisional')}")
    if "fatal_error" in result:
        print("fatal:", result["fatal_error"])
    for n in result.get("notes") or []:
        print("NOTE", n.get("kind"), n.get("detail"))
    for i in result.get("issues", [])[:20]:
        print(f"ISSUE {i['code']} {i['where'] or '-'}: {i['detail']}")
    for c in result.get("cells", []):
        print(f"N={c['N']:<3} gamma={c['gamma']:.2f} k={c['k']}/{c['n']} pub={c['published_k']} "
              f"med={c['median_t95_np']} pub_med={c['published_med_t95']} {c['verdict']}")


def main(argv=None, spec=TABLE2B):
    argv = sys.argv[1:] if argv is None else argv
    trace_dir = argv[0] if argv else _DEFAULT_TRACES
    out = argv[1] if len(argv) > 1 else _DEFAULT_OUT
    try:
        result = judge(trace_dir, spec)
    except Exception as exc:  # fail closed
        result = failure_result(trace_dir, f"{type(exc).__name__}: {exc}")
    try:
        write_result_atomic(out, result)
    except ValueError as exc:
        result = failure_result(trace_dir, f"result is not strict JSON: {exc}")
        write_result_atomic(out, result)
    print_summary(result)
    return {"PASS": 0, "INCOMPLETE": 2}.get(result.get("verdict"), 1)


if __name__ == "__main__":
    sys.exit(main())

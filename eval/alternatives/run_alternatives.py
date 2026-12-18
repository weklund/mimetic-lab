#!/usr/bin/env python3
"""Labeled Milestone 1 alternative ensembles. Not an official C-T2b run.

Reads the pre-registered protocol in eval/alternatives/design-v0.md.
Writes compact JSON under eval/alternatives/results/ only.
Refuses eval/traces/ and any official trace path.
Does not set contract_version. Every output carries an alternative schema label.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

SCHEMA = "mimetic-lab.alternative-summary.v0"
IS_OFFICIAL = False
ALPHA = 0.15
REWIRE = 0.15
N_STEPS = 800
NS = (50, 100, 200)
K_BY_N = {50: 6, 100: 12, 200: 20}
SEEDS = tuple(42 + r * 1000 for r in range(20))
PUBLISHED_GAMMAS = (1.01, 1.02, 1.03, 1.04, 1.05)
WIDE_GAMMAS = (
    0.25, 0.50, 0.75, 1.00, 1.10, 1.20, 1.30, 1.40, 1.50,
    1.75, 2.00, 2.25, 2.50, 2.75, 3.00,
)
D2_THRESHOLD = 0.95
D2_CONSECUTIVE = 10
FINAL_MODAL_WINDOW = 50

ENSEMBLES = {
    "alt-herding-v0": {
        "alternative_id": "alternative-1-neighbor-published-grid",
        "rule": "neighbor",
        "gammas": PUBLISHED_GAMMAS,
        "scored_on": ["bar_b", "strict"],
        "label": "primary",
        "formalization_delta": (
            "G4 recruitment reading without objects, rivalry, or G3. "
            "Neighbor-restricted count herding: P_i(j) proportional to n_i(j)^gamma "
            "for living j != i, with n_i(j) the count of graph neighbors of i targeting j. "
            "Not Black AC. Not an official C-T2b ensemble."
        ),
    },
    "alt-herding-wide-v0": {
        "alternative_id": "alternative-1-neighbor-wide-sweep",
        "rule": "neighbor",
        "gammas": WIDE_GAMMAS,
        "scored_on": ["bar_a"],
        "label": "primary",
        "formalization_delta": (
            "Same neighbor-restricted Alternative 1 rule as alt-herding-v0, "
            "on the pre-registered wide gamma sweep used for uniqueness bar (a). "
            "Not an official C-T2b ensemble."
        ),
    },
    "alt-herding-global-v0": {
        "alternative_id": "alternative-1-global-published-grid",
        "rule": "global",
        "gammas": PUBLISHED_GAMMAS,
        "scored_on": ["bar_b", "strict"],
        "label": "sensitivity",
        "formalization_delta": (
            "Alternative 1 global-count sensitivity, not primary. "
            "n_i(j) is the count of all other living agents targeting j, j != i. "
            "Not an official C-T2b ensemble."
        ),
    },
    "alt-herding-global-wide-v0": {
        "alternative_id": "alternative-1-global-wide-sweep",
        "rule": "global",
        "gammas": WIDE_GAMMAS,
        "scored_on": ["bar_a"],
        "label": "sensitivity",
        "formalization_delta": (
            "Alternative 1 global-count sensitivity on the wide sweep, not primary. "
            "Not an official C-T2b ensemble."
        ),
    },
    "alt-random-v0": {
        "alternative_id": "alternative-2-random-targeting",
        "rule": "random",
        "gammas": PUBLISHED_GAMMAS,
        "scored_on": ["bar_b", "strict"],
        "label": "negative-control",
        "formalization_delta": (
            "Non-Girardian negative control. Global uniform draw over living non-self "
            "targets with probability alpha = 0.15. No gamma in the rule. "
            "The published five-point grid is repeated so a flat outcome is visible. "
            "Not an official C-T2b ensemble."
        ),
    },
    "alt-linear-herding-v0": {
        "alternative_id": "alternative-3-linear-herding",
        "rule": "neighbor",
        "gammas": (1.00,),
        "scored_on": ["d2_rate", "peak_modal_vs_b2"],
        "label": "o7-slice",
        "formalization_delta": (
            "Linear herding, gamma = 1.00, O7 voter-model family. "
            "This is the gamma = 1.00 slice of alt-herding-wide-v0 on the same seeds "
            "and protocol, not a second independent test. "
            "Not an official C-T2b ensemble."
        ),
    },
}

_HERE = Path(__file__).resolve().parent
_REPO = _HERE.parent.parent
_DEFAULT_OUT = _HERE / "results"
_OFFICIAL_TRACE_MARKERS = (
    "eval/traces",
    "eval\\traces",
)


class OfficialPathError(ValueError):
    """Raised when a write target is an official trace path."""


def repo_root() -> Path:
    return _REPO


def assert_safe_output_path(path) -> Path:
    """Refuse eval/traces/ and any official trace path. Return the resolved path."""
    raw = Path(path)
    resolved = raw if raw.is_absolute() else (Path.cwd() / raw)
    resolved = resolved.resolve()
    text = str(resolved)
    traces = (_REPO / "eval" / "traces").resolve()
    if resolved == traces or traces in resolved.parents:
        raise OfficialPathError(
            f"refusing to write official trace path: {resolved}"
        )
    lowered = text.replace("\\", "/").lower()
    for marker in _OFFICIAL_TRACE_MARKERS:
        if marker.replace("\\", "/") in lowered:
            raise OfficialPathError(
                f"refusing to write official trace path: {resolved}"
            )
    # Also refuse a relative argument that names traces even before resolve quirks.
    raw_text = str(path).replace("\\", "/")
    if "eval/traces" in raw_text:
        raise OfficialPathError(
            f"refusing to write official trace path: {path}"
        )
    return resolved


def k_for_n(n: int) -> int:
    k = max(6, min(int(n * 0.12), 20))
    if k % 2:
        k -= 1
    return k


def graph_backend_info() -> dict:
    try:
        import networkx as nx
        return {
            "generator": "networkx.watts_strogatz_graph",
            "networkx_version": nx.__version__,
            "numpy_fallback": False,
            "rewire": REWIRE,
            "seeded_from": "trial seed",
            "notes": (
                "Undirected Watts-Strogatz graph. Same call shape as Black's pinned "
                "GirardSimulation at 89e7bbb: nx.watts_strogatz_graph(N, k, 0.15, seed=trial_seed). "
                "This alternative runner is not Black's model and is not an official C-T2b export."
            ),
        }
    except ImportError:
        return {
            "generator": "numpy Watts-Strogatz ring lattice with clockwise rewiring",
            "networkx_version": None,
            "numpy_fallback": True,
            "rewire": REWIRE,
            "seeded_from": "trial seed",
            "notes": (
                "networkx was not installed. Fallback: ring lattice of degree k, then "
                "clockwise rewiring of each lattice edge with probability 0.15, rejecting "
                "self-loops and duplicate edges. RNG is numpy.random.Generator(PCG64(trial_seed)) "
                "consumed only for graph construction."
            ),
        }


def rng_info() -> dict:
    return {
        "dynamics_rng": "numpy.random.default_rng(trial_seed)",
        "init": "for i in 0..N-1, draw uniform integer in 0..N-2 and skip i",
        "step_draws": (
            "at each step, rng.random(N) mix flags, then rng.random(N) categorical draws, "
            "both from the start-of-step target vector; draws applied together"
        ),
        "graph_rng": (
            "networkx seed=trial_seed when networkx is installed; otherwise a dedicated "
            "numpy Generator(PCG64(trial_seed)) used only for the fallback graph"
        ),
    }


def watts_strogatz_numpy(n: int, k: int, p: float, seed: int):
    """Standard WS: ring lattice, clockwise rewiring, no self-loops or duplicate edges."""
    if k % 2 or k < 2 or k >= n:
        raise ValueError(f"invalid WS parameters n={n} k={k}")
    rng = np.random.Generator(np.random.PCG64(seed))
    edges = set()
    half = k // 2
    for i in range(n):
        for d in range(1, half + 1):
            j = (i + d) % n
            a, b = (i, j) if i < j else (j, i)
            edges.add((a, b))
    # Clockwise rewiring, matching the usual NetworkX loop order.
    for d in range(1, half + 1):
        for i in range(n):
            j = (i + d) % n
            if rng.random() >= p:
                continue
            a, b = (i, j) if i < j else (j, i)
            if (a, b) not in edges:
                continue
            # Candidate targets exclude self and current neighbors.
            neighbors = set()
            for u, v in edges:
                if u == i:
                    neighbors.add(v)
                elif v == i:
                    neighbors.add(u)
            candidates = [w for w in range(n) if w != i and w not in neighbors]
            if not candidates:
                continue
            w = int(candidates[int(rng.integers(0, len(candidates)))])
            edges.remove((a, b))
            aa, bb = (i, w) if i < w else (w, i)
            edges.add((aa, bb))
    return _edges_to_undirected(n, edges)


def _edges_to_undirected(n: int, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def build_graph(n: int, k: int, seed: int):
    try:
        import networkx as nx
        g = nx.watts_strogatz_graph(n, k, REWIRE, seed=seed)
        adj = [sorted(g.neighbors(i)) for i in range(n)]
        return adj
    except ImportError:
        return watts_strogatz_numpy(n, k, REWIRE, seed)


def adjacency_edges(adj):
    us = []
    vs = []
    for u, nbrs in enumerate(adj):
        for v in nbrs:
            if u < v:
                us.append(u)
                vs.append(v)
    return np.asarray(us, dtype=np.int32), np.asarray(vs, dtype=np.int32)


def init_targets(n: int, rng: np.random.Generator) -> np.ndarray:
    targets = np.empty(n, dtype=np.int32)
    for i in range(n):
        draw = int(rng.integers(0, n - 1))
        targets[i] = draw if draw < i else draw + 1
    return targets


def agreement_from_targets(targets: np.ndarray) -> float:
    n = int(targets.size)
    if n == 0:
        return 0.0
    counts = np.bincount(targets, minlength=n)
    return float(counts.max() / n)


def time_to_95(modal_series, threshold=D2_THRESHOLD, consecutive=D2_CONSECUTIVE):
    """Same 0-based convention as eval/judge/judge_table2.time_to_95."""
    n = len(modal_series)
    for t in range(n - consecutive + 1):
        if all(modal_series[t + m] >= threshold for m in range(consecutive)):
            return t
    return None


def neighbor_counts(targets: np.ndarray, edge_u: np.ndarray, edge_v: np.ndarray) -> np.ndarray:
    n = int(targets.size)
    counts = np.zeros((n, n), dtype=np.int32)
    if edge_u.size:
        np.add.at(counts, (edge_u, targets[edge_v]), 1)
        np.add.at(counts, (edge_v, targets[edge_u]), 1)
    return counts


def global_counts(targets: np.ndarray) -> np.ndarray:
    n = int(targets.size)
    pop = np.bincount(targets, minlength=n).astype(np.int32)
    counts = np.broadcast_to(pop, (n, n)).copy()
    # Exclude the agent's own vote: n_i(j) is the count of all other living agents targeting j.
    counts[np.arange(n), targets] -= 1
    return counts


def draw_targets(counts: np.ndarray, gamma: float, rng: np.random.Generator, rule: str) -> np.ndarray:
    n = counts.shape[0]
    idx = np.arange(n)
    if rule == "random":
        weights = np.ones((n, n), dtype=np.float64)
        weights[idx, idx] = 0.0
    else:
        weights = np.power(counts.astype(np.float64), gamma)
        weights[idx, idx] = 0.0
        row_sum = weights.sum(axis=1)
        fallback = row_sum <= 0.0
        if np.any(fallback):
            uniform = np.ones((n, n), dtype=np.float64)
            uniform[idx, idx] = 0.0
            weights[fallback] = uniform[fallback]
    row_sum = weights.sum(axis=1, keepdims=True)
    probs = weights / row_sum
    cdf = np.cumsum(probs, axis=1)
    cdf[:, -1] = 1.0
    u = rng.random(n)
    drawn = (cdf < u[:, None]).sum(axis=1).astype(np.int32)
    drawn = np.minimum(drawn, n - 1)
    # Self-exclusion belt: a numerical edge must not return i.
    self_hit = drawn == idx
    if np.any(self_hit):
        drawn[self_hit] = (drawn[self_hit] + 1) % n
    return drawn


def run_trial(
    n: int,
    gamma: float,
    seed: int,
    rule: str,
    n_steps: int = N_STEPS,
    adj=None,
    record_targets: bool = False,
):
    """Run one labeled alternative trial. Returns compact summaries, not a trace."""
    k = k_for_n(n)
    if adj is None:
        adj = build_graph(n, k, seed)
    edge_u, edge_v = adjacency_edges(adj)
    rng = np.random.default_rng(seed)
    targets = init_targets(n, rng)
    agreement = np.empty(n_steps, dtype=np.float64)
    target_hist = [] if record_targets else None
    if record_targets:
        target_hist.append(targets.copy())
    for t in range(n_steps):
        start = targets
        if rule == "neighbor":
            counts = neighbor_counts(start, edge_u, edge_v)
        elif rule == "global":
            counts = global_counts(start)
        else:
            counts = np.zeros((n, n), dtype=np.int32)
        mix = rng.random(n) < ALPHA
        drawn = draw_targets(counts, gamma, rng, rule)
        targets = np.where(mix, drawn, start)
        agreement[t] = agreement_from_targets(targets)
        if record_targets:
            target_hist.append(targets.copy())
    t95 = time_to_95(agreement.tolist())
    out = {
        "seed": int(seed),
        "t95": None if t95 is None else int(t95),
        "converged": t95 is not None,
        "peak_modal": float(agreement.max()) if n_steps else 0.0,
        "final_modal": float(agreement[-FINAL_MODAL_WINDOW:].mean()) if n_steps else 0.0,
        "peak_gini": None,
        "steps_completed": int(n_steps),
    }
    if record_targets:
        out["targets"] = target_hist
        out["agreement"] = agreement.tolist()
        out["final_targets"] = targets.tolist()
    return out


def _cell_worker(payload):
    ensemble, n, gamma, seeds, n_steps, rule = payload
    g = 0.0 if gamma is None else gamma
    trials = [run_trial(n, g, seed, rule, n_steps=n_steps) for seed in seeds]
    return ensemble, n, gamma, summarize_cell(n, g, trials)


def summarize_cell(n: int, gamma: float, trials: list) -> dict:
    t95s = [tr["t95"] for tr in trials]
    conv = [t for t in t95s if t is not None]
    peaks = [tr["peak_modal"] for tr in trials]
    finals = [tr["final_modal"] for tr in trials]
    k_conv = len(conv)
    n_trials = len(trials)
    median = float(np.median(conv)) if conv else None
    return {
        "N": int(n),
        "k": k_for_n(n),
        "gamma": float(gamma),
        "n_seeds": n_trials,
        "converged_count": k_conv,
        "convergence_rate": k_conv / n_trials if n_trials else 0.0,
        "peak_modal_mean": float(np.mean(peaks)),
        "peak_modal_sd": float(np.std(peaks)),
        "final_modal_mean": float(np.mean(finals)),
        "final_modal_sd": float(np.std(finals)),
        "peak_gini": None,
        "peak_gini_note": "N/A: this alternative has no received-aggression vector",
        "median_t95_converged": median,
        "trials": [
            {
                "seed": tr["seed"],
                "t95": tr["t95"],
                "converged": tr["converged"],
                "peak_modal": tr["peak_modal"],
                "final_modal": tr["final_modal"],
                "peak_gini": None,
            }
            for tr in trials
        ],
    }


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def git_sha() -> str:
    head = _REPO / ".git"
    try:
        import subprocess
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=_REPO, text=True
        ).strip()
    except Exception:
        return "unknown"


def labeled_header(ensemble: str) -> dict:
    spec = ENSEMBLES[ensemble]
    return {
        "schema": SCHEMA,
        "is_official": IS_OFFICIAL,
        "ensemble": ensemble,
        "alternative_id": spec["alternative_id"],
        "formalization_delta": spec["formalization_delta"],
        "label": spec["label"],
        "rule": spec["rule"],
        "scored_on": spec["scored_on"],
        "not_official_c_t2b": True,
        "contract_version": None,
        "note": (
            "Labeled extension / alternative ensemble. Not an official C-T2b export. "
            "Do not score this file with the official Table 2b judge."
        ),
    }


def write_json(path: Path, payload: dict) -> None:
    safe = assert_safe_output_path(path)
    safe.parent.mkdir(parents=True, exist_ok=True)
    tmp = safe.with_suffix(safe.suffix + ".tmp")
    assert_safe_output_path(tmp)
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=None, separators=(",", ":"), sort_keys=False)
        fh.write("\n")
    os.replace(tmp, safe)


def run_ensemble(ensemble: str, seeds, n_steps: int, workers: int) -> dict:
    spec = ENSEMBLES[ensemble]
    jobs = []
    for n in NS:
        for gamma in spec["gammas"]:
            jobs.append((ensemble, n, gamma, tuple(seeds), n_steps, spec["rule"]))
    cells = []
    if workers <= 1:
        for job in jobs:
            _, _, _, cell = _cell_worker(job)
            cells.append(cell)
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futs = [pool.submit(_cell_worker, job) for job in jobs]
            done = {}
            for fut in as_completed(futs):
                ens, n, gamma, cell = fut.result()
                done[(n, gamma)] = cell
        for n in NS:
            for gamma in spec["gammas"]:
                cells.append(done[(n, gamma)])
    payload = labeled_header(ensemble)
    payload.update({
        "protocol": {
            "N": list(NS),
            "k_by_n": K_BY_N,
            "rewire": REWIRE,
            "alpha": ALPHA,
            "n_steps": n_steps,
            "expulsion": "none",
            "seeds": list(seeds),
            "gammas": list(spec["gammas"]),
            "update_schedule": "synchronous from the start-of-step state",
            "d1": "every living agent eligible; reported target is T_i; agreement = max_j count(T==j)/N",
            "d2": "t95 is the first 0-based t such that agreement[t+m] >= 0.95 for all m in 0..9",
            "d4": "peak_modal = max(agreement); final_modal = mean of last 50; peak_gini = null (N/A)",
        },
        "graph": graph_backend_info(),
        "rng": rng_info(),
        "cells": cells,
    })
    return payload


def copy_linear_from_wide(wide_payload: dict, seeds, n_steps: int) -> dict:
    payload = labeled_header("alt-linear-herding-v0")
    cells = [c for c in wide_payload["cells"] if abs(c["gamma"] - 1.00) < 1e-12]
    payload.update({
        "shared_with": "alt-herding-wide-v0",
        "shared_gamma": 1.00,
        "shared_note": (
            "These cells are the gamma = 1.00 slice of alt-herding-wide-v0 "
            "on the same seeds and protocol. Not a second independent test."
        ),
        "protocol": {
            "N": list(NS),
            "k_by_n": K_BY_N,
            "rewire": REWIRE,
            "alpha": ALPHA,
            "n_steps": n_steps,
            "expulsion": "none",
            "seeds": list(seeds),
            "gammas": [1.00],
            "update_schedule": "synchronous from the start-of-step state",
        },
        "graph": wide_payload["graph"],
        "rng": wide_payload["rng"],
        "cells": cells,
        "b2_published_peak_modal": 0.240,
    })
    return payload


def replicate_random_grid(base_cells_by_n: dict, seeds, n_steps: int) -> dict:
    """Random targeting has no gamma. Repeat the same (N, seed) outcomes on the 5-point grid."""
    payload = labeled_header("alt-random-v0")
    cells = []
    for n in NS:
        base = base_cells_by_n[n]
        for gamma in PUBLISHED_GAMMAS:
            cell = dict(base)
            cell["gamma"] = float(gamma)
            cell["gamma_unused"] = True
            cell["gamma_note"] = "Alternative 2 has no gamma; this row repeats the same runs."
            cells.append(cell)
    payload.update({
        "protocol": {
            "N": list(NS),
            "k_by_n": K_BY_N,
            "rewire": REWIRE,
            "alpha": ALPHA,
            "n_steps": n_steps,
            "expulsion": "none",
            "seeds": list(seeds),
            "gammas": list(PUBLISHED_GAMMAS),
            "gamma_in_rule": False,
            "update_schedule": "synchronous from the start-of-step state",
        },
        "graph": graph_backend_info(),
        "rng": rng_info(),
        "cells": cells,
    })
    return payload


def parse_args(argv=None):
    p = argparse.ArgumentParser(
        description="Run labeled Milestone 1 alternative ensembles (not official C-T2b)."
    )
    p.add_argument("--out-dir", default=str(_DEFAULT_OUT), help="JSON output directory")
    p.add_argument(
        "--ensembles",
        nargs="+",
        default=list(ENSEMBLES),
        choices=list(ENSEMBLES),
    )
    p.add_argument("--n-steps", type=int, default=N_STEPS)
    p.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 1))
    p.add_argument("--seeds", nargs="+", type=int, default=list(SEEDS))
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    out_dir = assert_safe_output_path(args.out_dir)
    t0 = time.perf_counter()
    written = []
    wide_payload = None
    random_base = None

    # Linear herding shares the wide-sweep gamma=1.00 cells.
    need_wide = (
        "alt-herding-wide-v0" in args.ensembles
        or "alt-linear-herding-v0" in args.ensembles
    )
    run_list = [e for e in args.ensembles if e not in ("alt-linear-herding-v0", "alt-random-v0")]
    if need_wide and "alt-herding-wide-v0" not in run_list:
        run_list.append("alt-herding-wide-v0")

    for ensemble in run_list:
        print(f"running {ensemble} (labeled alternative, not official C-T2b)", flush=True)
        payload = run_ensemble(ensemble, args.seeds, args.n_steps, args.workers)
        if ensemble == "alt-herding-wide-v0":
            wide_payload = payload
        if ensemble in args.ensembles:
            path = out_dir / f"{ensemble}.json"
            write_json(path, payload)
            written.append(path)
            print(f"  wrote {path}", flush=True)

    if "alt-random-v0" in args.ensembles:
        print("running alt-random-v0 (labeled alternative, not official C-T2b)", flush=True)
        # One run per (N, seed); gamma is unused.
        random_base = {}
        jobs = [("alt-random-v0", n, None, tuple(args.seeds), args.n_steps, "random") for n in NS]
        if args.workers <= 1:
            for job in jobs:
                _, n, _, cell = _cell_worker(job)
                random_base[n] = cell
        else:
            with ProcessPoolExecutor(max_workers=args.workers) as pool:
                futs = [pool.submit(_cell_worker, job) for job in jobs]
                for fut in as_completed(futs):
                    _, n, _, cell = fut.result()
                    random_base[n] = cell
        payload = replicate_random_grid(random_base, args.seeds, args.n_steps)
        path = out_dir / "alt-random-v0.json"
        write_json(path, payload)
        written.append(path)
        print(f"  wrote {path}", flush=True)

    if "alt-linear-herding-v0" in args.ensembles:
        if wide_payload is None:
            wide_path = out_dir / "alt-herding-wide-v0.json"
            with open(wide_path, encoding="utf-8") as fh:
                wide_payload = json.load(fh)
        payload = copy_linear_from_wide(wide_payload, args.seeds, args.n_steps)
        path = out_dir / "alt-linear-herding-v0.json"
        write_json(path, payload)
        written.append(path)
        print(f"  wrote {path}", flush=True)

    elapsed = time.perf_counter() - t0
    manifest = {
        "schema": SCHEMA,
        "is_official": IS_OFFICIAL,
        "alternative_id": "milestone-1-boundary-alternatives-v0",
        "formalization_delta": (
            "Labeled Milestone 1 boundary alternatives 1-3 against the published "
            "Table 2b protocol. Not an official C-T2b ensemble."
        ),
        "not_official_c_t2b": True,
        "contract_version": None,
        "design": "eval/alternatives/design-v0.md",
        "lab_scoring_picks": "PR #26 review 5878271329",
        "git_sha": git_sha(),
        "script_sha256": {
            "run_alternatives.py": file_sha256(_HERE / "run_alternatives.py"),
            "score_alternatives.py": file_sha256(_HERE / "score_alternatives.py")
            if (_HERE / "score_alternatives.py").is_file() else None,
        },
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "graph": graph_backend_info(),
        "rng": rng_info(),
        "ensembles": list(args.ensembles),
        "n_steps": args.n_steps,
        "seeds": list(args.seeds),
        "runtime_seconds": elapsed,
        "outputs": [p.name for p in written],
        "note": (
            "Labeled extension. Not an official C-T2b export. "
            "Official traces were not written."
        ),
    }
    write_json(out_dir / "manifest.json", manifest)
    print(f"runtime_seconds {elapsed:.3f}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

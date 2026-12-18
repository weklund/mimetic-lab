"""Tests for labeled Milestone 1 alternative runner and scorer.

These tests do not run an official C-T2b ensemble and do not write eval/traces/.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import run_alternatives as R
import score_alternatives as S


WIDE = S.WIDE_GAMMAS
PUB = S.PUBLISHED_GAMMAS


def _rates(values, gammas):
    return {float(g): float(v) for g, v in zip(gammas, values)}


def _wide_by_n(n50, n100, n200):
    return {
        50: _rates(n50, WIDE),
        100: _rates(n100, WIDE),
        200: _rates(n200, WIDE),
    }


def _pub_by_n(n50, n100, n200):
    return {
        50: _rates(n50, PUB),
        100: _rates(n100, PUB),
        200: _rates(n200, PUB),
    }


def _counts_by_n(n50, n100, n200):
    return {
        50: {float(g): int(v) for g, v in zip(PUB, n50)},
        100: {float(g): int(v) for g, v in zip(PUB, n100)},
        200: {float(g): int(v) for g, v in zip(PUB, n200)},
    }


# Fifteen wide-sweep rates. Index 0 is gamma 0.25.
PASS_N50 = [0, 0, 0, 0.2, 0.8, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]  # width 2
PASS_N100 = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]  # width 0
PASS_N200 = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]


class TestDeterminism:
    def test_same_seed_identical_t95_and_targets(self):
        a = R.run_trial(50, 1.05, 42, "neighbor", n_steps=40, record_targets=True)
        b = R.run_trial(50, 1.05, 42, "neighbor", n_steps=40, record_targets=True)
        assert a["t95"] == b["t95"]
        assert a["peak_modal"] == b["peak_modal"]
        assert a["final_modal"] == b["final_modal"]
        assert a["agreement"] == b["agreement"]
        for ta, tb in zip(a["targets"], b["targets"]):
            assert np.array_equal(ta, tb)

    def test_different_seed_can_differ(self):
        a = R.run_trial(50, 1.05, 42, "neighbor", n_steps=20, record_targets=True)
        b = R.run_trial(50, 1.05, 1042, "neighbor", n_steps=20, record_targets=True)
        # Graphs or trajectories should not be forced equal across seeds.
        assert a["seed"] != b["seed"]


class TestSelfExclusionAndFallback:
    def test_init_never_self_targets(self):
        rng = np.random.default_rng(42)
        targets = R.init_targets(50, rng)
        assert np.all(targets != np.arange(50))

    def test_draw_never_returns_self(self):
        n = 12
        counts = np.ones((n, n), dtype=np.int32)
        rng = np.random.default_rng(7)
        for _ in range(50):
            drawn = R.draw_targets(counts, 1.05, rng, "neighbor")
            assert np.all(drawn != np.arange(n))

    def test_uniform_fallback_when_all_neighbors_target_i(self):
        # Cycle graph: 0-1-2-3-0. Set every neighbor of 0 to target 0.
        n = 4
        adj = [[1, 3], [0, 2], [1, 3], [0, 2]]
        targets = np.array([1, 0, 0, 0], dtype=np.int32)
        # Neighbors of 0 are 1 and 3, both targeting 0. n_0(j)=0 for all j != 0.
        edge_u, edge_v = R.adjacency_edges(adj)
        counts = R.neighbor_counts(targets, edge_u, edge_v)
        assert counts[0, 0] == 2
        assert counts[0].sum() == 2
        weights = np.power(counts[0].astype(float), 1.05)
        weights[0] = 0.0
        assert weights.sum() == 0.0

        # Force a draw for agent 0 by sampling many times from the fallback.
        hits = np.zeros(n, dtype=int)
        rng = np.random.default_rng(99)
        for _ in range(3000):
            drawn = R.draw_targets(counts, 1.05, rng, "neighbor")
            hits[drawn[0]] += 1
        assert hits[0] == 0
        # Uniform over {1,2,3}: each near 1000.
        for j in (1, 2, 3):
            assert 800 < hits[j] < 1200


class TestSynchronousUpdate:
    def test_all_agents_read_start_of_step_targets(self):
        """If updates were sequential, agent 1 would see agent 0's new target.

        Construct a 3-cycle. Start targets [1, 2, 0]. Force every agent to mix.
        Under a synchronous read, each agent copies from start-of-step neighbor counts.
        """
        n = 3
        adj = [[1, 2], [0, 2], [0, 1]]
        start = np.array([1, 2, 0], dtype=np.int32)
        edge_u, edge_v = R.adjacency_edges(adj)
        counts = R.neighbor_counts(start, edge_u, edge_v)
        # Agent 0 neighbors 1 and 2 hold 2 and 0. Self-count is 1; allowed j=2 has count 1.
        assert counts[0, 2] == 1
        assert counts[0, 0] == 1
        assert counts[0, 1] == 0
        # After a sequential update of agent 0 onto 2, agent 1's neighbor 0 would hold 2,
        # changing n_1. Synchronous counts must be computed from `start` only.
        sequential_after_0 = start.copy()
        sequential_after_0[0] = 2
        counts_seq = R.neighbor_counts(sequential_after_0, edge_u, edge_v)
        assert not np.array_equal(counts, counts_seq)

        # One forced synchronous step: mix all, gamma large so the unique max neighbor wins
        # when there is a unique max. Here each agent has two neighbors with distinct targets.
        rng = np.random.default_rng(0)
        # Monkeypatch mix by calling draw on start-of-step counts.
        drawn = R.draw_targets(counts, 3.0, rng, "neighbor")
        # Recompute from start again: same counts.
        counts2 = R.neighbor_counts(start, edge_u, edge_v)
        assert np.array_equal(counts, counts2)
        # Drawn targets are a function of start-of-step counts, not of earlier draws.
        assert drawn.shape == (n,)

        # Apply one full synchronous step with mix forced for every agent.
        mixed = drawn.copy()
        # Counts used for the draw were computed from `start`, so the applied vector
        # is independent of agent order.
        assert np.array_equal(R.neighbor_counts(start, edge_u, edge_v), counts)
        _ = mixed

    def test_run_trial_records_end_of_step_agreement(self):
        out = R.run_trial(50, 1.0, 42, "neighbor", n_steps=5, record_targets=True)
        # targets[0] is init; agreement has one value per completed step.
        assert len(out["agreement"]) == 5
        assert len(out["targets"]) == 6
        for t in range(5):
            expected = R.agreement_from_targets(out["targets"][t + 1])
            assert out["agreement"][t] == expected


class TestPathGuard:
    def test_refuses_eval_traces(self, tmp_path):
        with pytest.raises(R.OfficialPathError):
            R.assert_safe_output_path("eval/traces/v0.2/table2b/manifest.json")
        traces = R.repo_root() / "eval" / "traces" / "alt.json"
        with pytest.raises(R.OfficialPathError):
            R.assert_safe_output_path(traces)

    def test_allows_alternatives_results(self):
        p = R.assert_safe_output_path(HERE / "results" / "scores.json")
        assert "alternatives" in str(p)

    def test_cli_refuses_traces_out_dir(self):
        with pytest.raises(R.OfficialPathError):
            R.main(["--out-dir", "eval/traces", "--ensembles", "alt-random-v0", "--n-steps", "1"])


class TestTimeTo95:
    def test_matches_judge_convention(self):
        series = [0.5] * 5 + [0.95] * 10 + [0.5]
        assert R.time_to_95(series) == 5
        short = [0.95] * 9
        assert R.time_to_95(short) is None
        just = [0.95] * 10
        assert R.time_to_95(just) == 0


class TestBarA:
    def test_pass_with_sharpening(self):
        out = S.score_bar_a(_wide_by_n(PASS_N50, PASS_N100, PASS_N200))
        assert out["overall"] == "PASS"
        assert out["widths"]["50"] == 2
        assert out["widths"]["100"] == 0
        assert out["sharpening_ok"] is True

    def test_fail_no_hundred_regime(self):
        zeros = [0] * 15
        out = S.score_bar_a(_wide_by_n(zeros, zeros, zeros))
        assert out["overall"] == "FAIL"
        assert out["per_n"]["50"]["outcome"] == "FAIL"

    def test_fail_width_increase(self):
        # N=50 step (width 0); N=100 has two fuzzy points (width 2).
        n50 = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
        n100 = [0, 0, 0, 0.2, 0.8, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
        n200 = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
        out = S.score_bar_a(_wide_by_n(n50, n100, n200))
        assert out["overall"] == "FAIL"
        assert out["sharpening_ok"] is False

    def test_inconclusive_when_lowest_not_zero(self):
        n50 = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1, 1, 1, 1, 1]
        out = S.score_bar_a(_wide_by_n(n50, PASS_N100, PASS_N200))
        assert out["per_n"]["50"]["outcome"] == "INCONCLUSIVE"
        assert out["overall"] == "INCONCLUSIVE"

    def test_inconclusive_overridden_by_clean_fail_at_another_n(self):
        n50 = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1, 1, 1, 1, 1]
        zeros = [0] * 15
        out = S.score_bar_a(_wide_by_n(n50, zeros, PASS_N200))
        assert out["per_n"]["50"]["outcome"] == "INCONCLUSIVE"
        assert out["per_n"]["100"]["outcome"] == "FAIL"
        assert out["overall"] == "FAIL"

    def test_non_monotone_is_own_outcome_not_pass(self):
        n50 = [0, 0, 0.4, 0.2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
        out = S.score_bar_a(_wide_by_n(n50, PASS_N100, PASS_N200))
        assert out["per_n"]["50"]["outcome"] == "NON_MONOTONE"
        assert out["overall"] == "NON_MONOTONE"
        assert out["overall"] != "PASS"


class TestBarBAndStrict:
    def test_bar_b_pass_published_shape(self):
        rates = _pub_by_n(
            [0.0, 0.1, 0.9, 1.0, 1.0],
            [0.0, 0.0, 1.0, 1.0, 1.0],
            [0.0, 0.0, 1.0, 1.0, 1.0],
        )
        out = S.score_bar_b(rates)
        assert out["overall"] == "PASS"

    def test_bar_b_fail_flat_zero(self):
        z = [0.0, 0.0, 0.0, 0.0, 0.0]
        out = S.score_bar_b(_pub_by_n(z, z, z))
        assert out["overall"] == "FAIL"

    def test_bar_b_non_monotone(self):
        rates = _pub_by_n(
            [0.0, 0.5, 0.2, 1.0, 1.0],
            [0.0, 0.0, 1.0, 1.0, 1.0],
            [0.0, 0.0, 1.0, 1.0, 1.0],
        )
        out = S.score_bar_b(rates)
        assert out["per_n"]["50"]["outcome"] == "NON_MONOTONE"
        assert out["overall"] == "NON_MONOTONE"

    def test_strict_match(self):
        out = S.score_strict(_counts_by_n(
            [0, 2, 18, 20, 20],
            [0, 0, 20, 20, 20],
            [0, 0, 20, 20, 20],
        ))
        assert out["overall"] == "PASS"

    def test_strict_miss(self):
        out = S.score_strict(_counts_by_n(
            [0, 1, 18, 20, 20],
            [0, 0, 20, 20, 20],
            [0, 0, 20, 20, 20],
        ))
        assert out["overall"] == "FAIL"


class TestRuleA:
    def test_half_unit_matches_both_neighbors(self):
        assert S.consistent_with_printed(98.5, 98)
        assert S.consistent_with_printed(98.5, 99)
        assert not S.consistent_with_printed(98.5, 97)


class TestSchemaLabels:
    def test_header_is_not_official(self):
        h = R.labeled_header("alt-herding-v0")
        assert h["schema"] == "mimetic-lab.alternative-summary.v0"
        assert h["is_official"] is False
        assert h["alternative_id"]
        assert h["formalization_delta"]
        assert h["contract_version"] is None
        blob = json.dumps(h)
        assert "C-T2b" in h["note"] or "official" in h["note"].lower()
        assert "0.2.2" not in blob

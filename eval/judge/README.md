# Judges

Official scorers for the evaluation contract ([`../contract.md`](../contract.md)). Mimetic Proofs runs them; Simulation does not score official traces.

| File | What it is |
|---|---|
| `judge_table2.py` | Official C-T2 judge (Table 2), contract v0.2.1 |
| `table2-result.json`, `table2-report.md` | The recorded C-T2 run (judge v0.2, traces on the shared box; see the report) |
| `judge_table2b.py` | Official C-T2b judge (Table 2b, 15 cells), see below |
| `table2b-result.json` | The official judge run on `eval/traces/v0.2/table2b` |
| `judge_table10.py` | Official C-T10 judge (Table 10, 48 AC and RA cells), see below |
| `table10-result.json` | The official judge run on the Table 10 v0.2.2 traces in GitHub Release `traces-table10-v0.2.2` |
| `rescore_from_result.py` | Not a judge. Re-applies the v0.2.1 cell rules to per-trial values recorded in a result file |
| `check_trace_hashes.py` | Confirms archived trial files are byte-identical to the ones a recorded run scored |
| `black_reference.py` | Test helper: loads Black's official metric code from a checkout at the pinned SHA |
| `test_judge.py`, `test_against_official.py` | Tests (below) |

## Running

```bash
python3 eval/judge/judge_table2.py eval/traces/v0.2/table2 eval/judge/table2-result.json
```

Exit status 0 means PASS, 1 means FAIL. The judge fails closed: a missing file, malformed trace, non-finite number, or internal error is a FAIL, never a crash, and the result file is replaced atomically so an earlier PASS cannot survive.

## Result format

The result file is strict JSON (no NaN or Infinity). Fields other tools may rely on:

| Field | Meaning |
|---|---|
| `verdict` | `"PASS"`, `"FAIL"`, or `"INCOMPLETE"` (C-T2b and C-T10; C-T2 is PASS or FAIL) |
| `provisional` | List of reasons the verdict cannot be official yet (for example, no saved script stdout). Empty when every comparison ran. |
| `checks` | `a_k_matches_published_all_cells`, `b_continuous_consistent_with_paper_all_cells`, `c_t95_recomputed_matches_recorded_series`, `d_med_t95_consistent_with_paper_all_cells`, `e_matches_script_output_all_cells` (`null` when no stdout was saved), `no_issues`, and the maximum recompute discrepancies |
| `legacy_checks_v0_2` | The v0.2 literal checks, kept for the record. Not part of the verdict. |
| `cells` | One object per published row: `gamma`, `k`, `published_k`, `cell_pass`, `checks`, medians under each rounding rule, computed and published values, `expected_script_row`, `script_row_diff`, Clopper-Pearson interval (report only), and per-trial values |
| `issues` | List of `{code, where, t, detail}`. `code` is stable and listed below; `where` is the trial id or null; `t` is the step or null; `detail` is human-readable and may change wording. |
| `paper_vs_script_notes` | Reported paper-versus-script differences (known mismatch 3) |
| `notes` | C-T2b: when a published median sits at an exact half unit from the printed integer |
| `trial_file_sha256` | SHA-256 of every trial file read |
| `archive` | C-T10, only with `--archive-hashes`: the GitHub Release asset (tag, URL, name, size, SHA-256) from the committed `HASHES.json`, plus the SHA-256 of that `HASHES.json`, its `SHA256SUMS`, and the scored `manifest.json`, and the number of scored trial files checked against `SHA256SUMS` |
| `fatal_error` | Present only when the judge could not run |

A PASS requires every cell to pass and `issues` to be empty.

## Issue codes

| Code | Contract clause | Raised when |
|---|---|---|
| `fatal` | Judge | The judge could not run (missing file, unreadable input, internal error) |
| `manifest.field` | Trace schema, manifest | A manifest field is missing or wrong (contract version, source SHA, cells) |
| `ensemble.trial_files` | Trace schema, layout | Trial files on disk do not match the expected count or `manifest.trial_ids` |
| `ensemble.seeds` | C-T2 | A cell does not have exactly the official seeds |
| `trial.json` | Trace schema | A trial file is not strict JSON (NaN, Infinity, or a literal such as `1e309`) |
| `trial.metadata` | C-T2, trial metadata | A metadata field is missing or differs from the C-T2 configuration |
| `series.shape` | Trace schema, series | A required series is missing, not a list, of the wrong length, or has wrong element types |
| `series.t` | Trace schema, series | `series.t` is not `0..n_steps-1` |
| `ids.alive_count` | Trace schema, series | `len(alive_ids[t]) != n_alive[t]`, or `n_alive` differs from N in a no-expulsion run |
| `ids.alive_duplicate` | Trace schema, series | `alive_ids[t]` repeats an id |
| `ids.alive_outside_population` | Trace schema, series | `alive_ids[t]` has an id outside `0..N-1` |
| `ids.eligible_count` | D1 | `len(eligible_ids[t]) != eligible_count[t]` |
| `ids.eligible_duplicate` | D1 | `eligible_ids[t]` repeats an id |
| `ids.eligible_not_alive` | D1 | `eligible_ids[t]` has an id not in `alive_ids[t]` |
| `ids.target_not_alive` | D1 | `top_targets[t]` has a target not in `alive_ids[t]` |
| `ids.self_target` | D1 | An eligible agent's top target is itself |
| `align.received_aggression` | D5 | `received_aggression[t]` is not aligned with `alive_ids[t]` |
| `align.targets` | D1 | `eligible_ids[t]` and `top_targets[t]` differ in length |
| `D1.agreement` | D1 | Recorded `modal_agreement` differs from agreement recomputed from `top_targets` |
| `D1.modal_target_id` | D1 | Recorded `modal_target_id` differs from the first-seen modal target |
| `D2.t95_series` | D2 | t95 from recomputed agreement differs from t95 of the recorded series |
| `D5.tension` | D5 | Recorded `system_tension` differs from `sum(received_aggression)` |
| `gini.series` | D4 | Recorded `aggression_gini` differs from the official gini of `received_aggression` |
| `script.stdout` | C-T2, script reference | The saved script stdout is missing, fails its SHA-256, or lacks a row |
| `script.row` | C-T2, script reference | A printed row of the unmodified script differs from the judge's recomputation |
| `v022.incomplete` | v0.2.2 incomplete trials | An incomplete trial (timed_out or steps_completed != n_steps_planned) after allowed rerun |
| `v022.multiple_reruns` | v0.2.2 rerun limit | More than one labeled rerun for the same seed |
| `v022.determinism` | v0.2.2 determinism check | Incomplete trial's per-step arrays do not match the completed rerun's prefix |
| `viability.evidence` | C-T10, D7 | A `viability` field disagrees with what the trial's own series and `expulsion_events` give: the official Use 2 trigger replayed on `modal_agreement`, the living set after each expulsion, `n_expulsions`, `n_alive`, `pct_consumed`, or official `classify_exhaustion` (`min_silence=500`). The cell counts a seed as viable only from this recomputation. |

## C-T2b (Table 2b)

```bash
python3 eval/judge/judge_table2b.py eval/traces/v0.2/table2b eval/judge/table2b-result.json
```

Exit status 0 is PASS, 1 is FAIL, 2 is INCOMPLETE. The spec is multi-N: 15 cells (N = 50, 100, 200 by gamma 1.01 to 1.05), 20 seeds each, 800 steps. Published counts and the three gamma 1.05 medians are in `PUB` in the judge, with their source cited there. Trial ids are `table2b-g{gamma:.2f}-N{N}-vAC-s{seed}`; a labeled rerun is `<trial_id>-rerun` with `rerun_of` set to the original (the `export_v02.py` convention), which requires contract_version 0.2.2.

- A trial is complete iff `timed_out` is false and `steps_completed == n_steps_planned`. A seed that completes without converging is a normal outcome. At most one labeled rerun per seed, only for an incomplete original, and the original's arrays must be a prefix of the rerun's.
- Cell verdict: INCOMPLETE if any seed is incomplete after the allowed rerun (no count, no verdict); FAIL if the cell is complete and its converged count (or its gamma 1.05 median, under rule A) misses the published value, or the cell has a structural problem; else PASS.
- Overall verdict: FAIL if any cell is FAIL or the ensemble has a structural issue. An INCOMPLETE cell never hides a FAIL. Otherwise INCOMPLETE if any cell is INCOMPLETE. PASS only if all 15 cells PASS.
- `SHA256SUMS` must cover and match `manifest.json`, `script_stdout.txt` and every trial file (`archive.hash`). The saved stdout is compared row by row for cells with no incomplete seed or rerun. A missing `SHA256SUMS` or `script_stdout.txt` is listed in `provisional`.


The official run in `table2b-result.json` is PASS on all 15 cells. The 2026-11-12 "C-T2b PASS" had no script in this repo and is not official. The N=100 and N=200 medians at gamma 1.05 are 98.5 and 102.5. 98.5 is an exact half unit from 98. It matches 98 under round-half-even, which is what Black's Table 2b script prints (`f"{np.median(converged):.0f}"` at the pinned SHA), and the paper's Table 2b integer 98 agrees with that. The same holds for Table 2 (known mismatch 3). It also passes under rule A's half-unit acceptance. It would not match under round-half-up, which gives 99. The same is true of 102.5 and 102 (round-half-up gives 103). Rule A was written after the C-T2 run (v0.2.1, 2026-11-11), before C-T2b was scored, and is formally adopted in PR #42, after C-T2b results were seen. The judge emits this in the result's `notes` field. The gamma 1.05 median is a required part of the C-T2b pass condition, not a judgment call.

Issue codes it adds to the table above: `ensemble.trial_files` (manifest.trial_ids differs from the files), `archive.hash` (SHA256SUMS does not match or cover the files), `v022.rerun_invalid` (a rerun of a complete trial, with no original, or naming the wrong original). A second labeled rerun fails as `trial.metadata`, because a rerun's id is fixed. `v022.incomplete` and `v022.determinism` do not make the result FAIL by themselves; every other code does.

## C-T10 (Table 10)

```bash
python3 eval/judge/judge_table10.py TRACE_DIR eval/judge/table10-result.json \
    --archive-hashes eval/traces/v0.2/table10/HASHES.json
python3 eval/judge/check_trace_hashes.py TRACE_DIR eval/judge/table10-result.json
```

Exit status 0 is PASS, 1 is FAIL or INCOMPLETE, 2 is a usage error. The spec is 48 claimed cells (AC and RA, N = 5, 10, ..., 40, gamma 1.05, 1.5, 2.0), 20 seeds each, 5000 steps. The LM and RL trials are listed under `report_only` and are not scored. The judge scores from the trial files and `manifest.json` only. The saved script stdout is a fact note and an optional cross-check under the contract, not an input the judge compares, so the C-T10 result has no `provisional` field.

The Table 10 v0.2.2 trial files are not committed. They are attached to GitHub Release `traces-table10-v0.2.2` as `table10-v0.2.2-traces.tar.gz`, and the manifest, checksums and saved stdout are committed under `eval/traces/v0.2/table10/`. `TRACE_DIR` is the extracted `eval/traces/v0.2/table10` from the asset, or any directory with the same `manifest.json` and `trials/`.

With `--archive-hashes`, the judge records the release asset URL and SHA-256 in the result's `archive` field (contract, Archive) and checks that `HASHES.json` and the `SHA256SUMS` beside it match the scored `manifest.json` and every scored trial file. A mismatch is a FAIL (`archive.hash`). It also records `trace_dir` as the directory holding that `HASHES.json`, `eval/traces/v0.2/table10`, which is the ensemble path inside the asset. `check_trace_hashes.py` then also checks that the release asset URL and SHA-256 in the result equal those in the committed `HASHES.json`.

The official run in `table10-result.json` is PASS on all 48 cells, with no issues. A C-T10 PASS upgrades claim B4 only, never G6.

Issue codes it adds to the table above: `archive.hash` (the release archive metadata is missing, malformed, or does not match the files scored).

## Tests

```bash
python3 -m unittest discover -s eval/judge -p 'test_*.py'
```

- `test_judge.py` builds a small ensemble that meets the contract and shows the judge PASSes it, then corrupts one thing at a time and shows each corruption FAILs with the issue code above. It also re-scores the recorded C-T2 per-trial values (all 13 cells pass under v0.2.1) and checks the schema's toy example. Tests assert on verdicts, `checks`, and issue codes, never on message wording.
- `test_judge_table2b.py` builds a small multi-N ensemble and shows the C-T2b judge PASSes it, FAILs on a complete miss even with an INCOMPLETE cell elsewhere, returns INCOMPLETE for timeouts and short runs, accepts one labeled rerun and rejects a second, counts a non-converged complete seed normally, and applies rule A at an exact half unit. It also re-runs the judge on the archived traces when Git LFS has materialized them, and checks they reproduce `table2b-result.json`.
- `test_judge_table10.py` builds small Table 10 ensembles and shows the C-T10 judge PASSes a valid one, returns INCOMPLETE for timeouts and short runs, handles labeled reruns and the determinism prefix check, checks viability evidence, and fails closed when an INCOMPLETE cell sits beside a FAIL cell. It also shows `--archive-hashes` records the release asset and turns a trial, manifest, or metadata mismatch into `archive.hash`.
- `test_against_official.py` runs the judge's `time_to_95`, agreement, and gini, and its stdout parser, against Black's own code at the pinned SHA on thousands of generated inputs, and checks that the schema's toy example is exactly what the official `record_metrics` writes. Nothing from Black's repository is copied here: point `BLACK_REPO` at a checkout of `maxwell-black/mimetic-desire-simulation` at `89e7bbb57db62e3c830a8ca672a0805080df3970`. The loader checks both files' SHA-256 before use. Without a checkout these tests skip; CI sets `REQUIRE_OFFICIAL=1` so they cannot skip there.

When you add a check to the judge, add its issue code here, a corruption test that triggers it, and make sure the valid-ensemble test still passes.

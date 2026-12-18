# Table 10 v0.2.2 archive: fact note

Status 2026-12-18, America/New_York. The traces are attached to a GitHub Release. The PR carries only the lightweight metadata. No PR is opened by this note.

## Ensemble

Fresh full canonical Table 10 export, contract v0.2.2, first pass only.

- Contract: eval/contract.md on mimetic-lab main, first line "# Evaluation contract v0.2.2". Manifest contract_version "0.2.2".
- Exporter repo commit: 3f0df25118e04afc7336c75d68e96307e983b74e (merge of PR #36). eval/wrappers/export_v02.py sha256 7ac1d2ce591d6239400a2fe9b467d991b3acb35f5a56f288fca4880c226fe355, equal to its .sha256 sidecar and to exporter_sha256 recorded in the manifest. eval/wrappers is unchanged between 3f0df25 and 67101ff.
- Black source pin: 89e7bbb57db62e3c830a8ca672a0805080df3970, clean tree. girard_2x2_v3.py sha256 4c9ffcf6d9118e524da7bce8de55cac5e0b5e3392db5ac349942182cde980be8. small_n_utils.py sha256 7306d1d5e9dfbad2d50240f350d1ed499d88fcb97bd919c58a2846160a32c178. exp_small_n_viability.py sha256 3b6a456c48d6b055667b29ecf32652a0639b9790f49bdf4771208366238ed5ca.
- PR #36 exporter tests: BLACK_REPO=/workspace/mimetic-desire-simulation python3 -m pytest eval/wrappers/test_export_v02.py -q gave 8 passed.
- Export command, as recorded in the manifest command field: `/workspace/t10-v022/mimetic-lab/eval/wrappers/export_v02.py /workspace/mimetic-desire-simulation exp_small_n_viability.py table10 /workspace/t10-v022/traces --source-sha 89e7bbb57db62e3c830a8ca672a0805080df3970 --contract 0.2.2 --timeout-seconds 600 --npz`
- Run wrapper: /workspace/t10-v022/run/run_first_pass.sh, started with nohup. Output root /workspace/t10-v022/traces was fresh.

## First pass

- timeout_seconds: 600.0 (manifest and all 1920 trial files).
- host: grok-bot-vm-158616692 (manifest and all 1920 trial files).
- rerun_of: null on the manifest and all 1920 trial files.
- Wrapper start 2026-12-05T10:22:00-05:00, end 2026-12-05T13:16:08-05:00, elapsed 10448 seconds. Manifest started_at 2026-12-05T10:22:01-05:00, ended_at 2026-12-05T13:16:08-05:00. Exit code 0.
- Exporter stderr: `[export_v02] wrote 1920 trials to /workspace/t10-v022/traces/table10; identical official reruns skipped: 0`
- Trial counts: 1920 trial JSON, 1920 sibling NPZ, 96 cells x 20 seeds, manifest lists 1920 trial_ids matching the files. Complete (timed_out == false and steps_completed == n_steps_planned == 5000): 1920. Incomplete or timed out: 0.
- Manifest sha256: 99ca0512e940996e59295a1cf97645b6496df4372c1e31b13f5d56a652946957.
- First-pass manifest copy: /workspace/t10-v022/run/manifest.first-pass.json, sha256 99ca0512e940996e59295a1cf97645b6496df4372c1e31b13f5d56a652946957, byte-identical to manifest.json. A copy is staged here as eval/traces/v0.2/table10/manifest.first-pass.json.
- script_stdout.txt is the captured export stdout, sha256 dad600f00ccac35dd5f91c5b731fda802213ddae0cfe143a7d4d6b14d941a4be.

## Reruns

Labeled reruns: 0. No seed was incomplete after the first pass, so no rerun was run. manifest.json was not rewritten after the first pass, and it still equals manifest.first-pass.json.

Known gap, held as a follow-up by Lab: manifest-level provenance. After a labeled rerun the manifest can carry the rerun's timeout_seconds and host instead of the first-pass values. That did not occur here because no rerun ran. The first-pass manifest copy stays authoritative for first-pass values.

## Scoring

Judge: eval/judge/judge_table10.py on mimetic-lab main at 67101ff4c0681dfa904d2dee67e56d4aa5411130, sha256 7be17b44d4ca78c5af6984fbc251b378effe5b687f56c9c977d455d71a3e13e1, JUDGE_VERSION 0.2.2.1. Judge run on 2026-12-18, 340 seconds, started 2026-12-18T12:24:23-05:00.

The judge reports 48 cells and 960 trials, which are the AC and RA cells that C-T10 claims. The 960 LM and RL trials are in the judge result as report_only.

Command:

```
cd /workspace/t10-v022/mimetic-lab && python3 eval/judge/judge_table10.py /workspace/t10-v022/traces/table10 /workspace/t10-v022/run/judge-table10-result.json
```

Exit code: 0

stdout, verbatim:

```
Verdict: PASS
Cells: 48
Trials: 960
  AC/1.05/5: 20 complete, 0 incomplete, 5/20 viable (25%), published 25% -> PASS
  AC/1.05/10: 20 complete, 0 incomplete, 15/20 viable (75%), published 75% -> PASS
  AC/1.05/15: 20 complete, 0 incomplete, 13/20 viable (65%), published 65% -> PASS
  AC/1.05/20: 20 complete, 0 incomplete, 18/20 viable (90%), published 90% -> PASS
  AC/1.05/25: 20 complete, 0 incomplete, 19/20 viable (95%), published 95% -> PASS
  AC/1.05/30: 20 complete, 0 incomplete, 17/20 viable (85%), published 85% -> PASS
  AC/1.05/35: 20 complete, 0 incomplete, 17/20 viable (85%), published 85% -> PASS
  AC/1.05/40: 20 complete, 0 incomplete, 18/20 viable (90%), published 90% -> PASS
  AC/1.5/5: 20 complete, 0 incomplete, 0/20 viable (0%), published 0% -> PASS
  AC/1.5/10: 20 complete, 0 incomplete, 0/20 viable (0%), published 0% -> PASS
  AC/1.5/15: 20 complete, 0 incomplete, 11/20 viable (55%), published 55% -> PASS
  AC/1.5/20: 20 complete, 0 incomplete, 12/20 viable (60%), published 60% -> PASS
  AC/1.5/25: 20 complete, 0 incomplete, 18/20 viable (90%), published 90% -> PASS
  AC/1.5/30: 20 complete, 0 incomplete, 17/20 viable (85%), published 85% -> PASS
  AC/1.5/35: 20 complete, 0 incomplete, 19/20 viable (95%), published 95% -> PASS
  AC/1.5/40: 20 complete, 0 incomplete, 19/20 viable (95%), published 95% -> PASS
  AC/2.0/5: 20 complete, 0 incomplete, 0/20 viable (0%), published 0% -> PASS
  AC/2.0/10: 20 complete, 0 incomplete, 1/20 viable (5%), published 5% -> PASS
  AC/2.0/15: 20 complete, 0 incomplete, 10/20 viable (50%), published 50% -> PASS
  AC/2.0/20: 20 complete, 0 incomplete, 13/20 viable (65%), published 65% -> PASS
  AC/2.0/25: 20 complete, 0 incomplete, 17/20 viable (85%), published 85% -> PASS
  AC/2.0/30: 20 complete, 0 incomplete, 14/20 viable (70%), published 70% -> PASS
  AC/2.0/35: 20 complete, 0 incomplete, 18/20 viable (90%), published 90% -> PASS
  AC/2.0/40: 20 complete, 0 incomplete, 16/20 viable (80%), published 80% -> PASS
  RA/1.05/5: 20 complete, 0 incomplete, 0/20 viable (0%), published 0% -> PASS
  RA/1.05/10: 20 complete, 0 incomplete, 5/20 viable (25%), published 25% -> PASS
  RA/1.05/15: 20 complete, 0 incomplete, 17/20 viable (85%), published 85% -> PASS
  RA/1.05/20: 20 complete, 0 incomplete, 17/20 viable (85%), published 85% -> PASS
  RA/1.05/25: 20 complete, 0 incomplete, 12/20 viable (60%), published 60% -> PASS
  RA/1.05/30: 20 complete, 0 incomplete, 16/20 viable (80%), published 80% -> PASS
  RA/1.05/35: 20 complete, 0 incomplete, 18/20 viable (90%), published 90% -> PASS
  RA/1.05/40: 20 complete, 0 incomplete, 16/20 viable (80%), published 80% -> PASS
  RA/1.5/5: 20 complete, 0 incomplete, 0/20 viable (0%), published 0% -> PASS
  RA/1.5/10: 20 complete, 0 incomplete, 0/20 viable (0%), published 0% -> PASS
  RA/1.5/15: 20 complete, 0 incomplete, 5/20 viable (25%), published 25% -> PASS
  RA/1.5/20: 20 complete, 0 incomplete, 13/20 viable (65%), published 65% -> PASS
  RA/1.5/25: 20 complete, 0 incomplete, 16/20 viable (80%), published 80% -> PASS
  RA/1.5/30: 20 complete, 0 incomplete, 17/20 viable (85%), published 85% -> PASS
  RA/1.5/35: 20 complete, 0 incomplete, 20/20 viable (100%), published 100% -> PASS
  RA/1.5/40: 20 complete, 0 incomplete, 18/20 viable (90%), published 90% -> PASS
  RA/2.0/5: 20 complete, 0 incomplete, 0/20 viable (0%), published 0% -> PASS
  RA/2.0/10: 20 complete, 0 incomplete, 0/20 viable (0%), published 0% -> PASS
  RA/2.0/15: 20 complete, 0 incomplete, 6/20 viable (30%), published 30% -> PASS
  RA/2.0/20: 20 complete, 0 incomplete, 15/20 viable (75%), published 75% -> PASS
  RA/2.0/25: 20 complete, 0 incomplete, 16/20 viable (80%), published 80% -> PASS
  RA/2.0/30: 20 complete, 0 incomplete, 19/20 viable (95%), published 95% -> PASS
  RA/2.0/35: 20 complete, 0 incomplete, 18/20 viable (90%), published 90% -> PASS
  RA/2.0/40: 20 complete, 0 incomplete, 13/20 viable (65%), published 65% -> PASS
```

stderr, verbatim: (empty)

Judge result JSON: judge-table10-result.json, sha256 d8cd8a9c62deb7774ca5448fde4b5472f31d21a40d1b254780ab5c9bedfe9388, issues list empty.

## Storage: GitHub Release

Wes chose, at 12:40 PM ET on 2026-12-18, to attach the Table 10 traces to a GitHub Release and keep the manifest, checksums and summary in the PR instead of Git LFS. Contract line 242 allows traces that back an official verdict to be "attached to a GitHub release, with their SHA-256 recorded in the judge result".

- Release tag: `traces-table10-v0.2.2`, target commit 67101ff4c0681dfa904d2dee67e56d4aa5411130, published 2026-12-18 12:47 PM ET.
- Release URL: https://github.com/weklund/mimetic-lab/releases/tag/traces-table10-v0.2.2
- Asset: `table10-v0.2.2-traces.tar.gz`
- Asset download URL: https://github.com/weklund/mimetic-lab/releases/download/traces-table10-v0.2.2/table10-v0.2.2-traces.tar.gz
- Asset size: 1450993031 bytes.
- Asset sha256: `07a9e56bb6dcb5d40254e1815a205e265f2ae61c7a74cbc0c11b66b239e2a8da`. GitHub reports the same digest. A fresh download of the asset was byte-identical to the local file.
- Contents: `eval/traces/v0.2/table10/` as staged, extracting at the repo root.

Download and verify:

```
curl -sSLO https://github.com/weklund/mimetic-lab/releases/download/traces-table10-v0.2.2/table10-v0.2.2-traces.tar.gz
sha256sum table10-v0.2.2-traces.tar.gz
# expect 07a9e56bb6dcb5d40254e1815a205e265f2ae61c7a74cbc0c11b66b239e2a8da
tar -xzf table10-v0.2.2-traces.tar.gz
cd eval/traces/v0.2/table10 && sha256sum -c SHA256SUMS
python3 eval/judge/check_trace_hashes.py eval/traces/v0.2/table10 <judge-table10-result.json>
```

`check_trace_hashes.py` compares the trial JSON files against `trial_file_sha256` in the judge result. On the staged directory it reported `1920/1920 recorded trial files present and identical; 0 problems`, exit 0. It checks trial JSON only, not the NPZ files; SHA256SUMS covers both.

Committed metadata versus asset: the committed `HASHES.json` adds the release tag, URLs, asset size and asset sha256, and the committed `SHA256SUMS` updates the `HASHES.json` line to match. Those two files therefore differ between the repo and the asset. Inside the asset, HASHES.json sha256 is 5c4fb99c70d136be6204043c9236a1b123956ff94dd8c53cf40ca2fc91a90ef7 and SHA256SUMS sha256 is 7a5b17a8d3c5658dd98b355adeb4273b4ddd5058c6e77e07b1eecbe15fdfda01. In the repo, HASHES.json sha256 is d5b6cfb8b248c3d1834d9616c7bc8a7e43c3128edadff262a035b342ed8c1277 and SHA256SUMS sha256 is 10eb324412781608113e49078cd3205cc2a74b489065421bea034429cdb52f7f. All 3840 trial lines are identical in both SHA256SUMS files, and the trial lines of the committed SHA256SUMS verify against the staged trials.

The asset sha256 is recorded in `eval/traces/v0.2/table10/HASHES.json` and in this note. It is not written into `judge-table10-result.json`, which is the judge's own output and is left unchanged (sha256 d8cd8a9c62deb7774ca5448fde4b5472f31d21a40d1b254780ab5c9bedfe9388). Whether the asset sha256 should also be added to the judge result is for Lab to decide.

## Archive layout

The release asset's eval/traces/v0.2/table10/ holds manifest.json, manifest.first-pass.json, script_stdout.txt with its origin and sha256 sidecars, HASHES.json, SHA256SUMS (3846 entries, verified), and trials/ with 1920 JSON and 1920 NPZ. The path eval/traces/v0.2/ follows the contract layout and the Table 2 and 2b archives; the traces themselves are contract 0.2.2. File hashes of the official manifest and trials are unchanged from the export.

## Epistemic limit

The judge verdict is evidence about Maxwell Black's model as specified at the pinned SHA, with the assumptions, seeds and config above. It does not show that Girard is true or proven. A C-T10 PASS upgrades B4 only, never G6. Issues #14, #15 and #16 stay open.

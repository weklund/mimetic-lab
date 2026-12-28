# Replaying M6f

[After the File Closes](../models/m6f.md) · [Design](../models/m6f-design.md) · [Claim map](../../claims/claims.yaml) · [Verdicts](verdicts.csv)

Use Python 3.12 at the repository root. After dependency installation the Python checks use local synthetic data only.

```sh
python -m pip install -r eval/e2/requirements.txt
python -m unittest eval.m6f.test_m6f -v
python -m eval.m6f --check
python -m eval.m6f.audit
python -m eval.m6f.report --check
```

Run `lake build` in [lean](../../lean/README.md) with the pinned toolchain and Mathlib dependencies. The build checks [L892](../../lean/SackTheorem/MissingResponse.lean) and [three axiom guards](../../lean/SackTheorem/MissingResponseAxiomAudit.lean). The ledger records this separate proof result. No Python verdict can certify a Lean proof.

## Publication order

1. [Preregistration and statements of L878 through L901](https://github.com/weklund/mimetic-lab/commit/a88ecc15d557970db745f9accdcd1dc290f20e91)
2. [Lean proof, guards and executable design before sampling](https://github.com/weklund/mimetic-lab/commit/2cfcfe8777b62592f38762031907aa86b88b19d2)
3. [First archive and all decisions](https://github.com/weklund/mimetic-lab/commit/8710460e6598e4f5727dfb1779cbe5294754b9ff)

The independent reconstruction and report were added afterward. For deliberate regeneration in a scratch checkout use `python -m eval.m6f --write` and `python -m eval.m6f.report --write`. The normal checks compare the files byte for byte. Every sample comes from the specified synthetic laws.

## Platform-specific replay

The original counts in this directory are unchanged. The first Ubuntu run differed at the binomial draws. The [comparison](../models/m6f.md#platform-replay) reports both changed decision counts. [portability.py](portability.py) directs Linux x86-64 to its [four additional files](linux-x86_64), preserving the common exact tables. Only macOS ARM64 and Linux x86-64 have tested archives. On any other platform, `--check` names the detected host and compares with the original macOS ARM64 reference in read-only mode. A mismatch there may reflect platform differences. On those hosts `--write` stops before sampling to protect the original files. All byte comparisons are exact.

On Linux x86-64, `--write` regenerates only the four alternate files and checks the five common tables. The independent audit uses the current platform's counts. The report recomputes both sets of summaries from the corresponding archived records on every host. It requires identical designs, thresholds, component statuses and claim verdicts, and verifies the published discrepancies. The figure and the primary report tables use the original run.

To check where the draws diverge, run the first command on each system with a different output filename and bring the two files together for the second command. [The diagnostic](trace_draws.py) verifies each native digest and lists the first differing call per stream, counting from one. It stops with an error if the generator state, input counts or probability already differ at that call.

```sh
python -m eval.m6f.trace_draws --write /tmp/mac.json  # use /tmp/linux.json on Linux
python -m eval.m6f.trace_draws --compare /tmp/mac.json /tmp/linux.json
```

## How to read the archive

* [laws.py](laws.py) supplies the eight synthetic response rules, four timing panels and ten planning scenarios. In [cells.csv](cells.csv) the probabilities are exact fractions. Read the final answer as target, other or insufficient. Hidden does not reveal which coordinator was assigned as the target.
* [exact.py](exact.py) constructs [contrasts.csv](contrasts.csv), [matches.csv](matches.csv), [thresholds.csv](thresholds.csv) and [budgets.csv](budgets.csv). The first three match columns use final response distributions, and the last adds all three probe laws. In the thresholds file below, at and above are the minimum over 16 corners one millionth before the cutoff, at it and one millionth after. The comparison also reads the published [M6e effects](../m6e/recording.csv) and [loss bounds](../m6e/loss.csv). A blank common threshold denotes no positive effect. The unequal-loss rows compute the actual interval separately from the hypothetical common threshold.
* [sample.py](sample.py) draws group counts using a sequence of binomial draws for the conditional outcomes. This integrates out label order and unobserved response paths. It preserves dependence within groups of 16 for shared sources. [counts.jsonl](counts.jsonl) has 84 records. Stage 1 uses the full 48 arms in registration order and three equally sized diagnostic groups. Stage 2 uses the 16 core timing arms. Stage 3 uses four audience arms, with four times the timing arm size. The two core studies have equal totals and independent draws.
* Each record retains its seed, arm size h, total observers per trial, arm totals across trials in target / other / insufficient / missing order, probe successes, decisions and estimates. Its SHA-256 covers the C-order trial counts as little-endian unsigned 16-bit integers of shape (4096, arms, 4) followed by probe counts of shape (4096, 3) for stage 1 only.
* [inference.py](inference.py) uses the whole assigned denominator. Linear endpoints and variances carry denominators h and h³. Product endpoints and variances use h² and h⁵. Sign checks use Python integers for the final square. [estimates.csv](estimates.csv) gives mean lower and upper completion endpoints and the mean 1.96 standard error half-width. Without missingness the endpoints agree. E, L, O and F denote early, late, reopen and load. EL, OL and LF subtract the second C from the first. JR and TR instead compare the raw late strong effects against reading alone.
* [rates.csv](rates.csv) uses all 4,096 trials per series. A panel suffix `weak` marks a failed neutral check, `raw` is the ungated C test, and `positive` includes the check. The direct C differences require both panels to qualify. The advance and recall probes are separate diagnostics. Empty, multiple, correct and wrong partition the compatibility results. Pair means the set contains exactly I and H. That count is included in multiple.
* [study.py](study.py) applies the unrounded decision rules. A component with a signed difference gives the difference of counts over 4,096. The L890 conjunction includes the exact check that I and H can never be distinguished by this screen. L892 is recorded separately from all numerical checks.
* [audit.py](audit.py) uses no simulation imports. It independently constructs probabilities in basis points, replays the registered streams and computes contrasts from direct proportions and all corners. It checks every digest, count and estimate under the same laws and seeds. [report.py](report.py) verifies the lightweight archive, claim map, proof links, generated tables and figure. Neither replay supplies independent behavioral data.

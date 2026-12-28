# Replaying I6

[Design](../models/i6-design.md) · [Results](../models/i6.md) · [Proof](../../lean/SackTheorem/RepeatedEvidence.lean) · [CI](../../.github/workflows/enumeration-tests.yml)

Use Python 3.12 with the [pinned packages](../e2/requirements.txt). Run from the repository root.

```sh
python -m unittest eval.i6.test_i6 eval.i6.test_portability -v
python -m eval.i6 --check
python -m eval.i6.report --check
(cd lean && lake build)
```

The evidence check recomputes the study with up to four worker processes. Use `python -m eval.i6 --write` on macOS ARM64 to replace the original files. On Linux x86-64 that command writes only the portability comparison. Running the checks never changes evidence. Running the report without its flag regenerates the SVG. The Lean build includes the [axiom audit](../../lean/SackTheorem/RepeatedEvidenceAxiomAudit.lean). The [numerical decisions](verdicts.csv) begin at L733. L730–L732 are proved in Lean.

## Cross-platform replay

The first Linux CI run passed the rational checks and forward audit but found a difference in the counts. We replayed the locked code in an x86-64 Linux container. Comparing the actual multinomial draws before classification found different count vectors in 12 of 300 streams under NumPy 2.5.5. Both runs used the registered PCG64 seeds, trial counts and cell probabilities. The [original macOS ARM64 results](https://github.com/weklund/mimetic-lab/commit/4cf6076f7012e846f869f7d676a54c1a2feb3105) remain the reported evidence. No pooling, replacement or selection across platforms.

CI runs both platforms. The macOS job compares all six files byte for byte. On Linux x86-64 the [comparison](portability.py) requires identical exact checks, forward audit and crossings. It also requires unchanged experiment design, stream identity, claim metadata and verdicts. It computes the SHA-256 of all three remaining files on each platform, lists the complete Linux integer outputs wherever they differ and reports every changed claim estimate. This must reproduce the [frozen Linux comparison](linux-x86_64.json) exactly. No numerical tolerance is added. Other platforms attempt the original replay.

## Reading and checking the archive

- [Exact calculations](exact.json) give 28 comparisons of complete ordered laws, including zero reports. The correlations describe two hypothetical readings from that channel, independent of transcript length. "None" means an error indicator has zero variance. The other 180 rows check the moments and I5's one-report law. [Group probabilities](laws.py) condition on cue alignment and mix the two possible record values before drawing independent groups.
- [Recovery](recovery.csv) uses h for shared error, e for downstream error, u for a single report's error and rho for the within-group correlation of two error indicators. The groups column gives the number measured out of 512. The k column gives reports per measured group. The audits column counts direct cue readings. Both analysts fit all their allowed rates. The truth column names L or GL in arm B and S or GS in arm C. Accuracy is balanced across truths and repeated on each row. The two forced rates sum to one. The two selective calls plus abstention sum to one. A blank conditional error means no calls. Within is the probability of estimating u to within three points. When k is zero the error estimate reflects the prior alone.
- [Counts](counts.json) gives the design list in h, e, groups, k, audits order and the integer outcomes. PCG64 entropy is [106041, arm, design, side] with zero-based indices, B before C and primary before copier. Divide forced counts by 131,072 for half-credit ties. Divide all others by 65,536. [Crossings](crossings.csv) give the first tested full-coverage count and every qualifying k under independence.
- [Fitting](recovery.py) uses count vectors ordered by X=D if audited, then by the number of matching reports, then Y=D, with false before true. Multiplicities for arranging groups cancel in the likelihood ratio. Multiplication across groups precedes integration over the nuisance grid. The posterior mean averages u using both rules. [Decision code](study.py) uses exact fractions of simulation counts for each claim threshold.
- [Independent checks](test_i6.py) include an exact rational posterior computed directly from the conditional voter probabilities. The [forward simulation](audit.py) draws the actual bits, with root 106042, replacing design index by the registered audit case. Its [archive](audit.json) uses the same cell order as the likelihoods.
- The [report check](report.py) verifies denominators, compares the audit-only endpoint to I5's exact 128 clean measurements and reconstructs the [numerical demonstration](../models/i6.md#numerical-demonstration-of-observational-equivalence) from integer counts. For each analyst and reading count, add forced primary credit for S at h = 4/27 to forced copier credit for GS at h = 0, then divide by four times the trial count. The check rounds the largest absolute departure from chance upward to a hundredth of a percentage point. It also verifies the five-reading comparison at a common h and the nine-reading choice and confidence rates.
- The platform check in the report compares rates over all trials separately from error among confident calls. The latter divides wrong calls by calls issued and requires at least one call on each platform. The [regression test](test_portability.py) checks that changing a reported figure fails verification. These supplementary checks score no claims.

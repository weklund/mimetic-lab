# Replaying I6

[Design](../models/i6-design.md) · [Results](../models/i6.md) · [Proof](../../lean/SackTheorem/RepeatedEvidence.lean) · [CI](../../.github/workflows/enumeration-tests.yml)

Use Python 3.12 with the [pinned packages](../e2/requirements.txt). Run from the repository root.

```sh
python -m unittest eval.i6.test_i6 -v
python -m eval.i6 --check
python -m eval.i6.report --check
(cd lean && lake build)
```

The evidence check recomputes the study with up to four worker processes. It compares files byte for byte. Use `python -m eval.i6 --write` to replace them. Running the report without its flag regenerates the SVG. The Lean build includes the [axiom audit](../../lean/SackTheorem/RepeatedEvidenceAxiomAudit.lean). The [numerical decisions](verdicts.csv) begin at L733. L730–L732 are proved in Lean.

## Reading and checking the archive

- [Exact calculations](exact.json) give 28 comparisons of complete ordered laws, including zero reports. The correlations describe two hypothetical readings from that channel, independent of transcript length. "None" means an error indicator has zero variance. The other 180 rows check the moments and I5's one-report law. [Group probabilities](laws.py) condition on cue alignment and mix the two possible record values before drawing independent groups.
- [Recovery](recovery.csv) uses h for shared error, e for downstream error, u for a single report's error and rho for the within-group correlation of two error indicators. The groups column gives the number measured out of 512. The k column gives reports per measured group. The audits column counts direct cue readings. Both analysts fit all their allowed rates. The truth column names L or GL in arm B and S or GS in arm C. Accuracy is balanced across truths and repeated on each row. The two forced rates sum to one. The two selective calls plus abstention sum to one. A blank conditional error means no calls. Within is the probability of estimating u to within three points. When k is zero the error estimate reflects the prior alone.
- [Counts](counts.json) gives the design list in h, e, groups, k, audits order and the integer outcomes. PCG64 entropy is [106041, arm, design, side] with zero-based indices, B before C and primary before copier. Divide forced counts by 131,072 for half-credit ties. Divide all others by 65,536. [Crossings](crossings.csv) give the first tested full-coverage count and every qualifying k under independence.
- [Fitting](recovery.py) uses count vectors ordered by X=D if audited, then by the number of matching reports, then Y=D, with false before true. Multiplicities for arranging groups cancel in the likelihood ratio. Multiplication across groups precedes integration over the nuisance grid. The posterior mean averages u using both rules. [Decision code](study.py) uses exact fractions of simulation counts for each claim threshold.
- [Independent checks](test_i6.py) include an exact rational posterior computed directly from the conditional voter probabilities. The [forward simulation](audit.py) draws the actual bits, with root 106042, replacing design index by the registered audit case. Its [archive](audit.json) uses the same cell order as the likelihoods. The [chart check](report.py) verifies denominators and compares the audit-only endpoint to I5's exact 128 clean measurements. This last check was added after the run and does not score any claim.

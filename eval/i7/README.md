# Replaying I7

[Design](../models/i7-design.md) · [Proofs](../../lean/SackTheorem/ImperfectVerification.lean) · [Findings](../models/i7.md) · [Decisions](verdicts.csv) · [CI](../../.github/workflows/enumeration-tests.yml)

Use Python 3.12 with the [pinned dependencies](../e2/requirements.txt). From the repository root run

```sh
python -m unittest eval.i7.test_i7 -v
python -m eval.i7 --check
python -m eval.i7.report --check
(cd lean && lake build)
```

The simulation runs up to four worker processes. Both macOS ARM64 and Linux x86-64 compare against the same archive byte for byte. Only `python -m eval.i7 --write` replaces evidence. The [five axiom guards](../../lean/SackTheorem/ImperfectVerificationAxiomAudit.lean) build with the Lean project.

## From the model to the records

1. [Laws](laws.py) starts from the I4 distribution over cue, display and vote. The [exact archive](exact.json) gives the eight collapsed probabilities at each of 500 grid points. Read bits in the order Z = D, A = D, Y = D with false before true. The witness section retains all sixteen signed (Z,A,D,Y) cells. It compares independent S with partly shared S, whose probabilities equal independent GS.
2. [Recovery](recovery.py) draws one categorical outcome per measured group. Each cell receives its exact number of integer slots in a common denominator. Sampling uses PCG64 and NumPy int64 draws with an exclusive upper bound. The cumulative edges use right insertion to skip empty intervals. In consecutive blocks of 1,024 trials draw pairs, Z alone and A alone in order, omitting empty strata. Within a stratum fill groups across each trial before the next trial. Log likelihoods use the known observation pattern and all measured groups jointly. Both analysts integrate over error rates after combining strata.
3. [Counts](counts.json) gives designs in (z,a,p,u,v,r) order. The first three fields count reports, checks and linked pairs. The last three are exact rational rates. Each seed is [107041, arm, design, side], indexed from zero with B before C and primary before copier. The two rows per seed use identical observations. Divide force_primary by 65,536 for half-credit ties. Divide confident counts by 32,768. The [audit](audit.py) uses separate draws of the underlying bits and shared error events. Its [archive](audit.json) gives 16 seeds with root 107042, replacing design by case, each with 65,536 groups.
4. [Recovery rates](recovery.csv) retain both truths. Balanced accuracy and joint status are repeated for each truth. Coverage counts both confident labels. Wrong is unconditional. Among_calls divides wrong by coverage and is blank if no calls were issued. Margin is one tenth of coverage minus wrong. [Matched comparisons](matched.csv) pair the primary at t with the copier at 1/10, using independent streams. Question 4 varies only the primary's sharing rate here.
5. [Crossings](crossings.csv) list every plan meeting each test with the simultaneous allowance. Checks varies the linked count at 2,048 reports. Pairs varies the fully paired group count. False copier varies r. A blank list means no tested value cleared the threshold. [Verdicts](verdicts.csv) use unrounded fractions. The joint value is the smallest of the five signed margins on accuracy, two coverages and two error conditions. Its target is zero. [Study code](study.py) keeps the Lean decisions separate.

The [tests](test_i7.py) independently compute small-sample posteriors with rational arithmetic using intersections of error intervals. They also check the cumulative sampler, zero-probability cells, decision thresholds, abstention and the direction of the contrasts. The [report check](report.py) verifies the derived tables against the integer archive and the claim map against the decisions.

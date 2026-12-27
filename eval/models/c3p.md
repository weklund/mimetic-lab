# C3p · The Timing of Influence

[Milestone 34](https://github.com/weklund/mimetic-lab/milestone/34) · [Published preregistration](https://github.com/weklund/mimetic-lab/blob/f9e5ffb0d4b695726e44db83fd8e9fd77368a5be/eval/models/c3p-design.md) · [Implementation before trials](https://github.com/weklund/mimetic-lab/commit/82251f94f6830fbc9095e808362afce07c066105) · [Evidence archive](https://github.com/weklund/mimetic-lab/commit/4dfb2be63c656c26e86db9c29974d47b84ca0c14) · [Claim map](../../claims/claims.yaml)

**Showing the alternative one turn earlier gave it an immediate lead under every rule. That lead reversed on the last display.** After the edited votes left, all five rules put the effect on early and late target balance within one percentage point. The apparent advantage of the older pair in [C3o](c3o.md#exploratory-analyses-of-public-history) also reversed when we changed the order used to attribute the gap.

These are results about a voting simulation. The agents store no private history. The study leaves human behavior, Girard’s theory, G4 and [priority 2](https://github.com/weklund/mimetic-lab/issues/66) open.

![C3p compares two appearances per side. The alternative leads at 48 and 49 and falls behind at 50. Under convex response the contribution ranking changes sign when positions 3 and 4 exchange places in the matching order.](../c3p/timing.svg)

## What changed?

In C3o we matched recent votes between two simulated histories. The fourth-newest pair accounted for more of the late difference than the third in all eight connected convex comparisons. Age 4 would appear twice more, at ticks 48 and 49. Age 3 would also appear twice more, at 49 and 50. That suggested an advantage for appearing earlier. The two pairs also had different contents, and the order of matching could have changed the answer.

We ran two tests. **The timing test changes what voters see.** It exchanges the same two assigned pairs and leaves all other starting positions fixed. **The order test changes how we divide up a gap.** It uses the unedited histories and considers every sequence for replacing five pairs. An effect attributed to a position can depend on which other positions already match.

### Reading the results

- Each of the twelve voters belongs to group A or B. At each tick two voters replace the oldest pair simultaneously. A new vote supports the original target, the alternative or neither. Each voter reads one vote at ages 1, 2, 4 and 5. Route 1100 reads the other group for the two younger ages. Route 0011 does so for the older ages. Local route 0000 contributes to the uncertainty correction and serves as a diagnostic.
- History P assigns four reversals to one named voter, ending at tick 30. History L assigns only that last reversal. We use each named voter separately. Every world enters the analysis. Responses are sign U, diminishing W, linear R, convex V and threshold T. The [design](c3p-design.md#process-and-shared-histories) gives the clock, weights and private signals.
- **Target balance** is half the difference between the fractions of ticks unanimous for the alternative and unanimous for the original. A one-point transfer of unanimous time from original to alternative raises balance by one point. Division includes any blank. We report both target rates because division can also change.
- Reported ranges cover connected **point estimates** unless labeled as intervals. Each direct prediction must hold for eight comparisons, covering two routes, two voters and two backgrounds. Each order prediction must hold for all four route and voter combinations and every required path. A and B in the tables identify the assigned voter.

## Four answers

### 1. Does earlier exposure matter?

At tick 47 we put two alternative votes at age 4 and two originals at age 3 in F. In S we exchanged them. Both groups had the same totals across F and S. This is a strong intervention. The edited totals can differ from the unedited history.

We measured the share of the two new ballots for the alternative in F minus S. Across the five rules the difference was **+14.246 to +26.378 points at 48**, **+1.967 to +5.376 at 49**, then **−17.884 to −12.325 at 50**. At 49 the two edited contributions cancel in both histories. Of the other visible pairs only the ballots cast at 48 can differ. That makes 49 a direct check that an earlier vote can influence a later one. At 50 both the last display and the intervening votes can matter. The design fixes appearance counts while changing which voters see a given side first.

### 2. Does age 4 consistently contribute more than age 3?

**No under convex response.** In fresh worlds we took each subset of five recent pairs from P and filled the rest from L. For each resulting roster we computed expected late balance over future votes. Along a path from L to P, the contribution of an age is the change when that age is replaced. G subtracts the age 3 contribution from the age 4 contribution. Only the intermediate rosters change across paths. The total gap between endpoints stays fixed.

The original paths 12345 and 54321 gave **+0.035 to +0.052 points**. Moving ages 3 and 4 past each other gives 12435 and 53421, with **−0.065 to −0.049 points**. All eight intervals in each set lie on the corresponding side of zero. These reproduce the original ranking (L577) and refute its extension to the interchanged paths (L582) and every path (L592).

Averaging the contributions over all 120 orders gives the difference in their Shapley values. The four convex estimates were −0.003 to −0.001 points and every interval included zero. **The mean ranking remains unresolved** (L587). The other rules also left direction unresolved for every registered order test. These results give no warrant for a general ranking of older and newer votes.

### 3. Does the lead produce more early unanimity for the alternative?

**None of the five rules met the one-point requirement.** After six free updates, the two imposed pairs had left and all twelve positions had voted again. At ticks 53–64 the balance difference under V was small and in the opposite direction, **−0.232 to −0.191 points**. All eight upper bounds were below zero. The other four rules left the strict positive prediction unresolved. All five met the one-point equivalence tests for both early balance and early division.

### 4. Does the advantage persist?

At ticks 109–120, all five rules again met equivalence for both balance and division. No rule met the persistence requirement. Under V the eight late estimates ranged from **−0.062 to −0.043 points**. For 0011, voter A, background P, the interval was [−0.120, −0.003] points. That single comparison refutes the uniform positive prediction L617. The other seven intervals include zero, so these bounds cannot establish a uniformly negative effect either. Equivalence at this resolution leaves room for small differences.

## Why two common updates remove the difference

[L558 in Lean](../../lean/SackTheorem/Timing.lean) allows any two pairs to be exchanged and any common pair to be published at 48 and at 50. The two overrides may differ from each other. The route assigns the same selector to ages 4 and 5, and both enter the sum with equal weight. At 49, exchanging the two contributions preserves each voter’s input once the pair at 48 agrees. The free ballots at 49 must therefore agree.

After the common pair at 50 is published, the only remaining difference can be the outgoing sixth pair. The [C3o step lemma](../../lean/SackTheorem/CrowdMemory.lean) gives identical full rosters at 51. Induction gives all later rosters under the same time-indexed inputs. This proof requires symmetry of the older contributions. A response sensitive to their order would require a separate argument.

All [five axiom checks](../../lean/SackTheorem/TimingAxiomAudit.lean) pin `propext` alone. The simulation separately forced two blank pairs. The controlled branches agreed at 49 and in every position at 51 in all 31,457,280 paired checks, including the local route. The controls use shared worlds and do not add independent observations.

## Registered evidence

[All 75 decisions](../c3p/verdicts.csv) · [4,050 interval slots](../c3p/intervals.csv) · [Direct rates](../c3p/cells.csv) · [32 subsets per condition](../c3p/hybrids.csv) · [Every age contribution](../c3p/contributions.csv)

B48, B49 and B50 measure alternative ballot share. E and L measure early and late balance. DE and DL measure early and late division. The L background is labeled separately. Direct comparisons use 524,288 paired worlds per condition. Order comparisons use 1,048,576, including the direct sample. CSV rates and limits use fractions. Tables use percentage points.

Each required simultaneous 95% interval must lie inside the registered region. A single disjoint interval refutes a prediction. The remaining cases stay stated. We use unrounded limits. The [registered correction](c3p-design.md#sample-precision-and-checks) includes every permutation and the average even where expressions coincide. The mean test uses within-world averages, including covariance. It has no extra factor of 120 in its sample size.

<!-- C3p results -->

### Registered decisions

Of 75 predictions, **36 reproduced, 14 were refuted and 25 remained stated**. Stated means unresolved. L558 is separate. IDs follow rule order across the row.

| Claims | Test | Points | U | W | R | V | T |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L559–563 | Initial ballots | ≥1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L564–568 | Next ballots | ≥1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L569–573 | Last display | ≤−1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L574–578 | Original paths | >0 | stated | stated | stated | reproduced | stated |
| L579–583 | Interchanged paths | >0 | stated | stated | stated | refuted | stated |
| L584–588 | Mean over paths | >0 | stated | stated | stated | stated | stated |
| L589–593 | Every path | >0 | stated | stated | stated | refuted | stated |
| L594–598 | Early balance | >0 | stated | stated | stated | refuted | stated |
| L599–603 | Early balance | ≥1 | refuted | refuted | refuted | refuted | refuted |
| L604–608 | Early balance | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L609–613 | Early division | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L614–618 | Late balance | >0 | stated | stated | stated | refuted | stated |
| L619–623 | Late balance | ≥1 | refuted | refuted | refuted | refuted | refuted |
| L624–628 | Late balance | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L629–633 | Late division | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |

### Joint tests

| Rule | B48 and early minimum | Both plus late minimum | Division within one point twice |
| --- | --- | --- | --- |
| U | refuted | refuted | reproduced |
| W | refuted | refuted | reproduced |
| R | refuted | refuted | reproduced |
| V | refuted | refuted | reproduced |
| T | refuted | refuted | reproduced |

### Alternative share of new ballots

F minus S, range of eight connected estimates in points.

| Rule | B48 | B49 | B50 |
| --- | ---: | ---: | ---: |
| U | +14.246 to +15.830 | +3.586 to +3.703 | −12.861 to −12.704 |
| W | +16.859 to +17.933 | +3.810 to +4.000 | −14.303 to −14.076 |
| R | +19.303 to +19.954 | +3.920 to +4.033 | −15.342 to −15.120 |
| V | +20.180 to +26.378 | +4.374 to +5.376 | −17.884 to −14.554 |
| T | +14.888 to +14.974 | +1.967 to +2.265 | −12.519 to −12.325 |

### Balance and division after the swap

F minus S, range of eight connected estimates in points.

| Rule | E | DE | L | DL |
| --- | ---: | ---: | ---: | ---: |
| U | −0.000254 to +0.000016 | −0.000032 to +0.000191 | 0 | 0 |
| W | −0.001 | −0.001 to +0.001 | 0 to +0.000016 | +0.000032 to +0.000048 |
| R | −0.008 to −0.005 | −0.007 to +0.001 | −0.000278 to +0.000135 | −0.000223 to +0.000413 |
| V | −0.232 to −0.191 | −0.175 to +0.142 | −0.062 to −0.043 | −0.024 to +0.011 |
| T | −0.000485 to −0.000350 | −0.000143 to +0.000207 | 0 | 0 |

### Convex response across matching orders

Age 4 contribution minus age 3, in points with simultaneous 95% limits. The last row averages the 120 orders in each world before computing uncertainty.

| Path | 1100 A | 1100 B | 0011 A | 0011 B |
| --- | ---: | ---: | ---: | ---: |
| 12345 | +0.052 [+0.038, +0.065] | +0.044 [+0.031, +0.058] | +0.040 [+0.027, +0.053] | +0.037 [+0.024, +0.050] |
| 54321 | +0.047 [+0.034, +0.061] | +0.045 [+0.031, +0.058] | +0.036 [+0.023, +0.049] | +0.035 [+0.022, +0.049] |
| 12435 | −0.065 [−0.078, −0.051] | −0.062 [−0.076, −0.049] | −0.051 [−0.065, −0.038] | −0.050 [−0.064, −0.037] |
| 53421 | −0.063 [−0.077, −0.049] | −0.063 [−0.077, −0.049] | −0.051 [−0.065, −0.038] | −0.049 [−0.062, −0.035] |
| mean | −0.001 [−0.014, +0.013] | −0.003 [−0.016, +0.010] | −0.002 [−0.015, +0.011] | −0.002 [−0.015, +0.011] |

Each row below counts orders within a single comparison. A positive interval lies entirely above zero. A nonpositive interval ends at or below zero. Shared histories and repeated contributions make these counts dependent.

| Route | Voter | Range of estimates | Positive | Nonpositive | Unresolved |
| --- | --- | ---: | ---: | ---: | ---: |
| 1100 | A | −0.098 to +0.100 | 49 | 49 | 22 |
| 1100 | B | −0.095 to +0.091 | 48 | 50 | 22 |
| 0011 | A | −0.077 to +0.078 | 47 | 49 | 24 |
| 0011 | B | −0.074 to +0.073 | 46 | 50 | 24 |

<!-- End C3p results -->

## Verification and reproduction

The [independent audit](../c3p/audit.py) reconstructs the graph by named voter, regenerates the dates and ballots from independent code, checks the controls and recomputes conditional expectations, paired moments, every interval and all decisions. The [forward calculation](../c3p/benchmark.py) averages over dates, prefixes, interventions and later draws from the initial state. All **420 direct predictions** were inside their intervals. The largest absolute discrepancy was **0.112 points**. Unedited late rates agreed with C3o within 10⁻¹¹.

For the order test we integrate future votes over 59,049 retained states while sampling the paired histories. The hybrid distribution depends on their coupling. We never multiply the two marginal laws. The separate backward calculation matched the conditional values to 10⁻¹¹ before rounding. Numerical checks do not rescore any predictions.

Use Python 3.12 with the [pinned dependencies](../e2/requirements.txt) and the repository Lean toolchain. From the root run the following commands.

```sh
set -e
python -m unittest eval.c3p.test_c3p -v
for rule in U W R V T
do
  python -m eval.c3p --replay --rule "$rule"
  python -m eval.c3p.audit --rule "$rule"
  python -m eval.c3p.benchmark --rule "$rule" --check
done
python -m eval.c3p.report --check
(cd lean && lake build)
```

Each [rule archive](../c3p/) includes a JSON record, a per-tick CSV, a numerical benchmark and three gzip arrays in row-major order. Conditions run 0000, 1100, 0011 with voter A then B within each.

| File suffix | Type and shape | Meaning |
| --- | --- | --- |
| `-cuts.bin.gz` | Little-endian unsigned 32-bit, 6 × 2 × 1,048,576 | P then L. Six base-nine digits, newest least significant. A pair has digit 3(1−A)+(1−B) for signed ballots A and B. |
| `-outcomes.bin.gz` | Unsigned bytes, 6 × 4 × 524,288 × 7 | PF, PS, LF, LS. Alternative ballot counts at 48, 49, 50, then early alternative, early original, late alternative, late original unanimous counts. Denominators 2, 2, 2, 12, 12, 12, 12. |
| `-law.bin.gz` | Little-endian float64, 3 × 59,049 | Expected late balance by route and retained five-pair code before rounding. |

JSON path hashes cover signed bytes by world, then tick, A before B. P and L include ticks 0–47. Free paths include the edited start at 42–47 and votes through 120. Paths prefixed C stop at 51. The date hash covers the four unsigned window choices per world. Subset bit zero selects age 1 from P. The integer sums and cross-products use conditional balances in millionths. The archived cross-products preserve covariance between contributions and orders.

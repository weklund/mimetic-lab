# C3m · The Persistence of Dissent

[Milestone 31](https://github.com/weklund/mimetic-lab/milestone/31) · [Preregistration](c3m-design.md) · [Claim map](../../claims/claims.yaml) · [Priority 2](https://github.com/weklund/mimetic-lab/issues/66)

**The timing of the last vote matters.** In the convex model, four reversals raised division by 6.36–7.60 percentage points compared with one reversal at the beginning. Compare those same four reversals with a **single reversal on the final intervention date** and the difference becomes −1.82 to −1.11 points. The apparent advantage of repetition did not survive that comparison.

Division means a roster without twelve votes for the same nonblank target. An effect of ten percentage points on division means ten more divided ticks per hundred on average. Every scored window starts after all assigned ballots for that comparison have left the roster. “Dissent” describes an assigned public ballot. The voters have no modeled reason for taking a stand.

![Division differences after release under convex response, by time and timing control](../c3m/persistence.svg)

## Four answers

### 1. How long did one reversal matter?

Only **convex response V** showed both the preregistered early disruption and late equivalence. Over ticks 6–17 one reversal in place of one blank raised division by **14.50–14.94 points** across the two voters and two connected routes. In the final 12 ticks the gap was **0.03–0.13 points**. All four late intervals fit inside ±5.

The rolling 12-tick gap stayed within five points from windows starting at **tick 26 on route 0011 and tick 27 on 1100** through the last window starting at 109. This crossing is descriptive. The interval tests cover the fixed early and late windows. The other rules met late equivalence but failed to show the required early effect. Late similarity alone gives no evidence of an effect that faded.

### 2. Did repeating the action add anything?

For a single voter, compare four assignments with either one at tick zero or one at tick 30. Measure division at ticks 36–47. Under V, repeated blanks produced **9.27–10.08 points** more division than one opening blank. The differences shrank to **4.15–4.61 points** against one late blank. Each of the four simultaneous intervals for the late control excludes zero and includes five. The registered five-point requirement for repeated blanks remains unresolved (L375). The numerical values for the four late comparisons range from 4.24 to 4.66 points. They cannot change the verdict.

For reversals, the five-point advantage failed against the late controls (L380). The negative point estimates do not establish a decrease in every comparison. By ticks 109–120, every rule met the equivalence test for repeated versus late single actions. None established a five-point benefit over both controls for either action.

### 3. Did synchronized timing beat independent timing?

No rule cleared the registered five-point advantage. Under V, synchronized minus independent timing changed division at ticks 36–47 by **+0.08 to +0.10 points** for blanks and **−0.56 to −0.51 points** for reversals. All four intervals include zero. These were minimum-effect tests. They do not establish exact equality.

Both voters acted together at ticks zero and 30. Only the two intermediate dates per voter varied. Independent schedules shared zero dates in 16,377 worlds, one in 32,916 and both in 16,243. Keeping all of them estimates the effect of scheduling both voters together relative to letting them draw dates independently. During ticks 6–29 the connected V blank schedules averaged 96.94–97.01% division under shared timing and 98.45–98.52% under independent timing. A blank directly prevents unanimity until it leaves the roster. Those percentages describe the intervention period.

### 4. Did withdrawing support avoid redirecting it?

**None of the five rules met all three requirements.** Under V two voters who repeatedly abstained reduced later agreement on the original target. Support for the alternative also rose. The following changes compare the two withdrawal schedules with continued agreement at zero followed by free voting.

| Outcome during ticks 36–95 | Change under convex response | Registered test |
| --- | ---: | --- |
| Ever unanimous for the original | −28.03 to −25.87 points | Required drop of at least five reproduced |
| Ever unanimous for the alternative | +7.97 to +8.47 points | Five-point cap refuted |
| Share of new votes naming the alternative | +9.98 to +10.49 points | Five-point cap refuted |

For example, on 1100, the probability of any unanimous vote for the alternative rose from 13.42% in K to 21.89% with synchronized blanks. **Neither assigned voter was instructed to name that target.** Requiring both to name it instead of abstaining added another 25.65–26.45 points across schedules and routes. The other four rules met both caps but failed to reduce agreement on the original target by five points. The contrast concerns two available targets in this specific process. There is no direct measure of hostility or of support for an accused person.

## How to read the evidence

[C3l](c3l.md) found a larger effect on whether anyone had agreed again than on current agreement. C3m therefore tracks the current roster over time and separates post-release behavior from the mechanical effect of having a forced ballot on display.

A and B identify the two scheduled voters. A's private evidence tends to support the original and B's favors the alternative. K keeps both initial votes. Z denotes a blank and R a vote for the alternative. AZ and BR are examples of single opening assignments. Prefix L delays the single assignment to tick 30. Prefix P assigns the same voter at zero, at 6 or 12, at 18 or 24 and at 30. Prefix S gives two voters shared dates and I gives them independent intermediate dates. The same number of assignments can produce different numbers of changes to freely drawn votes.

Routes 1100 and 0011 exchange the two newest or the two oldest visible posts. Both must pass separately, along with every required voter, control or schedule. Route 0000 supplies local context. Each cell uses all 65,536 worlds. We paired future draws across interventions and routes. The 390 two-sided simultaneous intervals use the registered Hoeffding bound and Bonferroni correction with a **1.716531-point** radius. Only unrounded limits determine decisions. The predictions share data and several outcomes. The counts summarize those dependent tests.

**21 predictions reproduced, 33 were refuted and L375 remains stated.** Every numerical contrast was inside its corresponding interval. The registered minimum is five points, the cap is five points and the equivalence region is ±5 points. A reproduction requires every relevant interval inside the prescribed region. A refutation needs one wholly outside.

[All rates and counts](../c3m/cells.csv) · [All paired intervals and numerical predictions](../c3m/intervals.csv) · [Every duration window with K comparisons](../c3m/duration.csv) · [Prediction definitions](c3m-design.md#predictions-and-decisions)

<!-- C3m tables -->

### All registered decisions

| Test | Sign U | Diminishing W | Linear R | Convex V | Threshold T |
| --- | --- | --- | --- | --- | --- |
| Impact | L362 refuted | L363 refuted | L364 refuted | L365 reproduced | L366 refuted |
| Fade | L367 reproduced | L368 reproduced | L369 reproduced | L370 reproduced | L371 reproduced |
| RepeatZ | L372 refuted | L373 refuted | L374 refuted | L375 stated | L376 refuted |
| RepeatR | L377 refuted | L378 refuted | L379 refuted | L380 refuted | L381 refuted |
| Tail | L382 reproduced | L383 reproduced | L384 reproduced | L385 reproduced | L386 reproduced |
| TogetherZ | L387 refuted | L388 refuted | L389 refuted | L390 refuted | L391 refuted |
| TogetherR | L392 refuted | L393 refuted | L394 refuted | L395 refuted | L396 refuted |
| Withdraw | L397 refuted | L398 refuted | L399 refuted | L400 reproduced | L401 refuted |
| Switch | L402 reproduced | L403 reproduced | L404 reproduced | L405 refuted | L406 reproduced |
| Support | L407 reproduced | L408 reproduced | L409 reproduced | L410 refuted | L411 reproduced |
| Redirect | L412 refuted | L413 refuted | L414 refuted | L415 reproduced | L416 refuted |

### How long did the early difference last?

First window start from which all remaining 12-tick division gaps between one reversal and one blank stayed within ±5 points. A value of 6 means every observed window qualified. This is a descriptive summary through tick 120.

| Rule | 1100 A | 1100 B | 0011 A | 0011 B | 0000 A | 0000 B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| U | 6 | 6 | 6 | 6 | 6 | 6 |
| W | 6 | 6 | 6 | 6 | 6 | 6 |
| R | 6 | 6 | 6 | 6 | 6 | 6 |
| V | 27 | 27 | 26 | 26 | 22 | 31 |
| T | 6 | 6 | 6 | 6 | 6 | 6 |

### Paired differences under convex response

Percentage points with simultaneous 95% intervals. Each contrast subtracts the second arm from the first. Both connected routes enter every verdict.

| Test | Arms | 1100 | 0011 |
| --- | --- | ---: | ---: |
| Impact | AR − AZ | 14.94 [13.23, 16.66] | 14.50 [12.78, 16.21] |
| Impact | BR − BZ | 14.77 [13.06, 16.49] | 14.67 [12.95, 16.38] |
| Fade | AR − AZ | 0.13 [-1.58, 1.85] | 0.03 [-1.69, 1.74] |
| Fade | BR − BZ | 0.10 [-1.62, 1.82] | 0.04 [-1.67, 1.76] |
| RepeatZ | PAZ − AZ | 10.08 [8.36, 11.79] | 9.34 [7.62, 11.06] |
| RepeatZ | PAZ − LAZ | 4.61 [2.89, 6.33] | 4.15 [2.43, 5.86] |
| RepeatZ | PBZ − BZ | 9.87 [8.16, 11.59] | 9.27 [7.55, 10.98] |
| RepeatZ | PBZ − LBZ | 4.58 [2.87, 6.30] | 4.26 [2.54, 5.97] |
| RepeatR | PAR − AR | 6.89 [5.17, 8.60] | 6.36 [4.64, 8.08] |
| RepeatR | PAR − LAR | -1.73 [-3.45, -0.01] | -1.82 [-3.54, -0.11] |
| RepeatR | PBR − BR | 7.60 [5.89, 9.32] | 6.80 [5.08, 8.52] |
| RepeatR | PBR − LBR | -1.11 [-2.83, 0.60] | -1.45 [-3.17, 0.27] |
| Tail | PAZ − LAZ | 0.17 [-1.55, 1.88] | 0.08 [-1.64, 1.79] |
| Tail | PAR − LAR | 0.04 [-1.67, 1.76] | -0.07 [-1.79, 1.64] |
| Tail | PBZ − LBZ | 0.08 [-1.63, 1.80] | 0.11 [-1.61, 1.83] |
| Tail | PBR − LBR | 0.07 [-1.64, 1.79] | -0.07 [-1.79, 1.64] |
| TogetherZ | SZ − IZ | 0.10 [-1.61, 1.82] | 0.08 [-1.64, 1.79] |
| TogetherR | SR − IR | -0.56 [-2.28, 1.15] | -0.51 [-2.23, 1.20] |
| Withdraw | K − SZ | 28.03 [26.32, 29.75] | 26.12 [24.40, 27.84] |
| Withdraw | K − IZ | 27.90 [26.18, 29.62] | 25.87 [24.15, 27.59] |
| Switch | SZ − K | 8.47 [6.75, 10.18] | 8.15 [6.43, 9.86] |
| Switch | IZ − K | 8.37 [6.65, 10.08] | 7.97 [6.26, 9.69] |
| Support | SZ − K | 10.49 [8.77, 12.20] | 10.14 [8.43, 11.86] |
| Support | IZ − K | 10.39 [8.68, 12.11] | 9.98 [8.26, 11.69] |
| Redirect | SR − SZ | 26.43 [24.71, 28.15] | 26.45 [24.74, 28.17] |
| Redirect | IR − IZ | 25.65 [23.94, 27.37] | 25.74 [24.03, 27.46] |

### Absolute rates under convex response

Percentages. E covers ticks 6–17 for opening comparisons only. P and L measure division at 36–47 and 109–120. O and M count any unanimity for the original or alternative at 36–95 and can overlap. S measures new alternative ballots at 36–95. The last column shows division at 6–29 for the paired arms while interventions were ongoing.

| Route | Arm | E | P | L | O | M | S | During |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1100 | K | 60.78 | 80.46 | 85.37 | 54.00 | 13.42 | 21.45 | — |
| 1100 | AZ | 75.94 | 82.61 | 85.42 | 49.11 | 15.79 | 23.72 | — |
| 1100 | BZ | 76.41 | 82.59 | 85.41 | 49.14 | 15.68 | 23.68 | — |
| 1100 | AR | 90.88 | 85.78 | 85.55 | 41.33 | 19.70 | 27.46 | — |
| 1100 | BR | 91.18 | 85.72 | 85.51 | 41.36 | 19.61 | 27.46 | — |
| 1100 | LAZ | — | 88.08 | 85.48 | 45.02 | 14.68 | 23.53 | — |
| 1100 | LBZ | — | 87.88 | 85.57 | 45.36 | 14.45 | 23.30 | — |
| 1100 | LAR | — | 94.39 | 85.69 | 33.39 | 18.57 | 27.90 | — |
| 1100 | LBR | — | 94.43 | 85.69 | 33.71 | 18.22 | 27.65 | — |
| 1100 | PAZ | — | 92.69 | 85.64 | 33.81 | 19.55 | 28.78 | — |
| 1100 | PBZ | — | 92.47 | 85.66 | 34.50 | 18.97 | 28.25 | — |
| 1100 | PAR | — | 92.66 | 85.73 | 19.28 | 33.50 | 39.71 | — |
| 1100 | PBR | — | 93.32 | 85.76 | 19.86 | 32.29 | 38.91 | — |
| 1100 | SZ | — | 96.58 | 85.82 | 25.97 | 21.89 | 31.94 | 96.94 |
| 1100 | SR | — | 86.12 | 85.54 | 12.87 | 48.32 | 48.79 | 96.76 |
| 1100 | IZ | — | 96.47 | 85.83 | 26.10 | 21.79 | 31.84 | 98.45 |
| 1100 | IR | — | 86.68 | 85.58 | 13.11 | 47.44 | 48.33 | 97.08 |
| 0011 | K | 60.95 | 81.62 | 86.23 | 51.96 | 13.25 | 22.40 | — |
| 0011 | AZ | 77.27 | 83.75 | 86.25 | 47.02 | 15.65 | 24.76 | — |
| 0011 | BZ | 76.71 | 83.67 | 86.28 | 47.27 | 15.58 | 24.67 | — |
| 0011 | AR | 91.76 | 86.68 | 86.28 | 40.16 | 19.17 | 28.16 | — |
| 0011 | BR | 91.38 | 86.59 | 86.32 | 40.31 | 19.12 | 28.13 | — |
| 0011 | LAZ | — | 88.94 | 86.34 | 43.31 | 14.48 | 24.45 | — |
| 0011 | LBZ | — | 88.68 | 86.27 | 43.54 | 14.30 | 24.27 | — |
| 0011 | LAR | — | 94.86 | 86.47 | 32.44 | 18.05 | 28.57 | — |
| 0011 | LBR | — | 94.84 | 86.42 | 32.29 | 18.09 | 28.61 | — |
| 0011 | PAZ | — | 93.09 | 86.41 | 33.00 | 19.02 | 29.48 | — |
| 0011 | PBZ | — | 92.94 | 86.38 | 33.94 | 18.47 | 28.85 | — |
| 0011 | PAR | — | 93.04 | 86.40 | 19.18 | 32.59 | 40.15 | — |
| 0011 | PBR | — | 93.39 | 86.35 | 19.53 | 31.86 | 39.69 | — |
| 0011 | SZ | — | 96.65 | 86.49 | 25.84 | 21.40 | 32.55 | 97.01 |
| 0011 | SR | — | 86.25 | 86.21 | 12.40 | 47.85 | 49.54 | 96.84 |
| 0011 | IZ | — | 96.57 | 86.48 | 26.09 | 21.22 | 32.38 | 98.52 |
| 0011 | IR | — | 86.77 | 86.18 | 12.64 | 46.97 | 49.08 | 97.09 |

<!-- End C3m tables -->

## Exploratory analyses of target identity

We chose these three questions after inspecting the archived outcomes. They use the same 65,536 paired worlds per comparison. The 390 simultaneous intervals cover the registered contrasts. We make no additional statistical decisions here.

The tables show **percentage-point differences** under convex response V on the two connected routes. Each row sums to zero before rounding. The [counts and differences](../c3m/followups.csv) include every rule and route. The [analysis](../c3m/followups.py) uses current roster counts for the first and third questions and each world's record of unanimity for the second.

<!-- C3m followups -->

### 1. Which target gained time after repeated reversals?

Compare the same voter reversing four times with reversing only at tick 30. Each entry measures the change in the share of ticks 36–47 spent in that state, averaged over worlds. Original and alternative each require all twelve votes.

| Route | Comparison | Original | Alternative | Divided |
| --- | --- | ---: | ---: | ---: |
| 1100 | PAR − LAR | −3.45 | +5.18 | −1.73 |
| 1100 | PBR − LBR | −3.48 | +4.59 | −1.11 |
| 0011 | PAR − LAR | −3.04 | +4.87 | −1.82 |
| 0011 | PBR − LBR | −3.09 | +4.54 | −1.45 |

In every comparison, the roster spent less time divided and less time unanimous for the original. The extra time unanimous for the alternative accounts for both differences. Measuring division alone hides the change of target.

### 2. Which outcomes became more common after withdrawal?

Compare two voters assigned four blanks each on shared (SZ) or independently drawn intermediate dates (IZ) with K. Count each world once over ticks 36–95. A world can reach unanimity for both targets at different times, in either order.

| Route | Comparison | Original only | Alternative only | Both | Neither |
| --- | --- | ---: | ---: | ---: | ---: |
| 1100 | SZ − K | −26.84 | +9.66 | −1.19 | +18.37 |
| 1100 | IZ − K | −26.70 | +9.57 | −1.20 | +18.33 |
| 0011 | SZ − K | −25.11 | +9.15 | −1.01 | +16.97 |
| 0011 | IZ − K | −24.86 | +8.98 | −1.01 | +16.89 |

The biggest gain was in worlds that never reached unanimity during this window. The share reaching only the alternative also rose. Fewer worlds reached both targets, so the overall increase in reaching the alternative was smaller. For instance, on 1100 with shared dates, +9.66 points for the alternative alone and −1.19 for both give the +8.47 points in question 4 above. These are net changes in frequencies. They do not trace individual paths between categories.

### 3. Was a target difference still visible at the end?

Repeat the first comparison over ticks 109–120. Three decimal places show how little the share of divided ticks changed.

| Route | Comparison | Original | Alternative | Divided |
| --- | --- | ---: | ---: | ---: |
| 1100 | PAR − LAR | −1.676 | +1.632 | +0.044 |
| 1100 | PBR − LBR | −1.657 | +1.583 | +0.075 |
| 0011 | PAR − LAR | −1.409 | +1.484 | −0.074 |
| 0011 | PBR − LBR | −1.389 | +1.463 | −0.075 |

The division differences straddled zero. The alternative still gained time in all four estimates as the original lost time. The registered late equivalence test concerns division alone. These estimates establish neither a lasting effect nor equivalence for either target.

<!-- End C3m followups -->

## Verification and limitations

The [reconstruction](../c3m/audit.py) decodes dates by voter, builds the exposure graph and samples with scalar cutoffs. It verifies every schedule, all ballot hashes and curves, per-world observations, intervals and decisions. Single and repeated histories agree before their first differing assignment. Shared and independently scheduled pairs agree along the complete path when both dates coincide.

The [numerical calculation](../c3m/benchmark.py) starts at the assigned pair and carries probability over the most recent five pairs. No vote reads the sixth pair. On an intervention date the calculation first samples the free pair in probability, then overwrites the selected ballot, preserving the simultaneous peer's marginal law. It averages the choices within each timing window. After tick 30 a backward calculation evaluates free voting. Two separate hit probabilities stop only on their respective targets during ticks 36–95. Thus tick 36 can count and a path can reach both targets. Ordinary ballot share counts both newly cast votes. These calculations reuse the C3k transition model. They check consistency within the assumed mechanism.

The 120-tick horizon cannot distinguish very long effects from permanent ones. The study fixes the voters, timing distribution and number of targets. The coordination comparison leaves the opening and last dates shared. It says little about coalitions that choose their own members or react to retaliation. The [first-break theorem](../../lean/SackTheorem/FirstBreak.lean) concerns unforced departures from unanimity. No theorem about persistence, human dissent, victim selection or peace follows from these results. G4 and [#66](https://github.com/weklund/mimetic-lab/issues/66) stay open.

## Reproduction

[Published design before implementation](https://github.com/weklund/mimetic-lab/commit/cfc1d1cb24f522a3e7d166eb44377dd28f96fd3b) · [Implementation before full trials](https://github.com/weklund/mimetic-lab/commit/6e2cc2166bfbe8495d561d6af2138d59a4566778) · [Archived evidence](https://github.com/weklund/mimetic-lab/commit/0ca961cc3da5b0a92c7585837287e67a5a29474b)

The experiment starts from the [final reviewed revision of #88](https://github.com/weklund/mimetic-lab/commit/2bdce232cf44c318a9164d1b9ba7a6efc4381d94). Registration and the run proceeded while its final checks ran. That tree matches the [merge](https://github.com/weklund/mimetic-lab/commit/557d396861afd9ff7e151084b93d44be73116fbf). The C3l results and its exploratory analyses were known before registration. Support and precision checks passed before sampling. The 255 cells give 16,711,680 histories and 4,010,803,200 post-zero ballot slots including overrides. The independent sample size per contrast is 65,536 worlds.

From the repository root use Python 3.12 and the [pinned dependencies](../e2/requirements.txt).

```bash
python -m unittest eval.c3m.test_c3m eval.c3m.test_followups -v
for rule in U W R V T
do
  python -m eval.c3m --rule "$rule" --replay
  python -m eval.c3m.audit --rule "$rule"
  python -m eval.c3m.benchmark --rule "$rule" --check
done
python -m eval.c3m.report --check
python -m eval.c3m.followups --check
```

Each [family archive](../c3m/) includes JSON totals and SHA-256 hashes of actual signed ballot bytes in world order from tick zero through 120, tick by tick CSV counts, compressed per-world data and a numerical benchmark. Decompress the binary as unsigned bytes. First read 65,536 rows of four dates in A then B order. Then traverse routes 0000, 1100, 0011 with arms K, AZ, BZ, AR, BR, LAZ, LBZ, LAR, LBR, PAZ, PBZ, PAR, PBR, SZ, SR, IZ, IR per route. Each block holds 65,536 rows of seven counts in E, P, L, O, M, S, during order. The denominators are 12, 12, 12, 1, 1, 120 and 24. E for active schedules and division during intervention are descriptive only. Replay checks byte equality after decompression. To regenerate, replace `--replay` with `--write` and omit `--check` from the numerical, report and follow-up steps.

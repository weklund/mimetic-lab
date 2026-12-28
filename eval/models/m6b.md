# M6b · Who Speaks, Who Gets Named, and Why?

[Milestone 43](https://github.com/weklund/mimetic-lab/milestone/43) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Preregistration](m6b-design.md) · [Decisions](../m6b/verdicts.csv) · [Replay](../m6b/README.md)

**The safest claim this experiment could support is about expressed choices.** In the synthetic rehearsal we could often distinguish a shift toward naming anyone from a shift toward one particular target. Even perfect knowledge of the group totals left open whether anyone switched targets. And an analyst that correctly recovered each of six listed mechanisms at least 99.92% of the time confidently mislabeled simple repetition as hostility in 16,382 of 16,384 trials when that explanation was omitted.

The examples use invented probabilities and deliberately matched rules. No person took part. **15 checks reproduced, eight were refuted and two remain unresolved.** L774 is still an untested prediction about people. No G claim changes. The lab retains its single M6 test.

## How to read the experiment

In [M6a’s workshop case](../m6a/screens.md), two coordinators could have removed a booking. An earlier reader names one of them. The synthetic observer may name either coordinator as responsible or say there is insufficient evidence to name either. We assign a target even when the observer never sees that nomination.

| Who sees the answer? | Nomination hidden | Nomination shown | Disclosure effect |
| --- | --- | --- | --- |
| Only the research team | PH | PS | PS − PH |
| Also the earlier reader | VH | VS | VS − VH |

For each outcome, the **audience interaction** is the visible disclosure effect minus the confidential one. The reference case uses 35% target naming in PH, PS and VH, and 45% in VS. The interaction is ten percentage points. The three questions test different obstacles to learning from that number.

## 1 · Which answers go missing?

**Equal response rates across experimental arms can hide sharply different biases.** At 4,800 independent observers and 3% expected skips in every arm, the same underlying choices yielded 9,778 positive calls under one loss pattern and 1,395 under its reverse. The 51.17-point difference measures how often the conservative analysis detected the effect. The true interaction stayed fixed at ten points.

![Probability of detecting the audience interaction by expected skip rate, using the same latent ballots](../m6b/power.svg)

The analysis assigns missing answers in the least favorable way for each direction, keeps everyone in the denominator and accounts for sampling uncertainty across blocks. “Matching shy” makes those who agree with the displayed nomination disproportionately likely to skip in VS. “Other shy” makes nonmatches more likely to skip there. Inflate combines the latter with selective loss of matches in PS. Attenuate reverses those pressures. Hidden groups lose answers independently. The [specified tilt](m6b-design.md#q1--how-much-does-it-matter-who-skips) is an assumption for stress testing.

<!-- power -->
| Expected skips | Random | Matching shy | Other shy | Inflate | Attenuate |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0% | 94.48% | 94.48% | 94.48% | 94.48% | 94.48% |
| 0.5% | 89.12% | 87.64% | 90.26% | 91.69% | 86.57% |
| 1% | 80.23% | 75.99% | 83.25% | 87.53% | 73.06% |
| 2% | 54.11% | 42.49% | 63.51% | 75.50% | 35.32% |
| 3% | 25.73% | 13.92% | 38.82% | 59.68% | 8.51% |
| 4% | 8.20% | 2.44% | 17.83% | 41.47% | 1.06% |
| 5% | 1.75% | 0.19% | 6.05% | 24.99% | 0.04% |
<!-- /power -->

Three implications for planning follow from the [155 comparisons](../m6b/loss.csv).

* At 4,800 independent observers, the lowest detection rate with 0.5% skips was 86.57%. At 1% it fell to 73.06%. Under varying effects across blocks it fell further to 66.96%. Even 6,880 independent observers with 2% random skips attained only 70.08%.
* When the true effect was zero, dropping missing observations under inflating selection at 4% skips gave a false positive direction in 3,282 trials (20.03%). That sits too close to the 20% threshold to decide L799. The conservative positive rate stayed below 2.5% across the entire null grid. Minimum envelope coverage was 94.82% across all 155 rows.
* With equal independent loss the population lower bound reaches zero at 4.76% skips. The corresponding thresholds under attenuating and inflating selection are 3.60% and 7.84% under the registered laws. The latter is an analytic extrapolation beyond the 5% sweep. These are limits of an analysis that permits arbitrary completion. They are poor recruitment targets because sampling error matters even below the threshold.

**Why the missingness problem cannot always be solved by adding observers.** Suppose each arm records 65 target choices, 65 alternatives, 60 explicit abstentions and ten skips per 200. Split the hidden skips evenly. Give all ten skipped VS answers to the target and all ten skipped PS answers to the alternative. The full interaction is +5 points. Reverse those two choices and it is −5 points. Every observed count remains identical. This [exact example](../m6b/exact.json) uses unrestricted completions, outside the five probabilistic loss patterns.

## 2 · Did the audience change the target or the willingness to name someone?

Consider two visible groups with the same starting split of 35 target, 35 alternative and 30 abstaining per 100. Hold the confidential groups fixed.

| What happens after disclosure? | Target | Alternative | Abstain | Any name | Target among namers |
| --- | ---: | ---: | ---: | ---: | ---: |
| Starting split | 35 | 35 | 30 | 70 | 50.00% |
| Target selection changes | 45 | 25 | 30 | 70 | 64.29% |
| More synthetic observers name someone | 45 | 45 | 10 | 90 | 50.00% |
| Both margins change | 45 | 35 | 20 | 80 | 56.25% |

**The target gain is identical in all three examples.** Retaining alternative choices and explicit abstentions lets the analyst see why the totals differ. For unconditional shares, twice the target interaction equals the sum of the any-name interaction and the target-minus-alternative interaction. Also examine the fraction choosing the target among those naming anyone. In the [preregistered definition of D(q)](m6b-design.md#q2--does-the-audience-change-who-gets-named-or-whether-anyone-is-named), each group consists of the synthetic observers who named someone in that condition. Changes in the ratio can reflect changes in who speaks.

These are probabilities of a **positive interaction call** at 4,800 observers. We used a two-sided 95% interval for target naming and 97.5% intervals for each of the two diagnostic margins. Both margins must be positive for the last column.

<!-- naming -->
| Synthetic case | Target | Any name | Target among namers | Both margins |
| --- | ---: | ---: | ---: | ---: |
| flat | 2.40% | 1.31% | 1.28% | 0.01% |
| identity | 94.64% | 1.20% | 97.28% | 1.17% |
| willingness | 94.81% | 100.00% | 1.35% | 1.35% |
| mixed | 94.43% | 94.68% | 34.20% | 32.50% |
| salience | 99.56% | 100.00% | 1.09% | 1.09% |
| private_drop | 95.75% | 1.23% | 97.09% | 1.19% |
<!-- /naming -->

Detecting a change is easier than demonstrating that the other margin stayed close to zero. At 6,880 observers the probability of both a positive result on the changing margin and a 90% interval inside ±5 points on the stable margin was only **45.61%** for target selection and **10.93%** for willingness. At 12,800, detecting both positive shifts in the mixed case reached 77.45%, below the registered 80% requirement even after the simulation allowance.

Two additional traps emerged in the [diagnostic grid](../m6b/choice.csv).

* **Salience.** The target share among namers rises from 50% to 65% in both settings. Only visible naming expands from 70% to 90%. Net support for the target still shows a six-point interaction. At 12,800, net support gave a positive call in 51.09% of trials and the conditional split did so in 1.15%.
* **Private decrease.** Only confidential target naming falls. With 4,800 observers, 91.94% of trials show a positive interaction with an unresolved visible disclosure effect. Reporting both component contrasts matters.

**Can we count individual switches?** Even if we imagine both possible answers for each observer, the margins 35/35/30 and 45/25/30 allow every number from zero to 35 alternative-to-target switches per 100. Ten synthetic observers could switch directly. Alternatively, ten who would have named the other person could abstain, while ten who would have abstained could name the target. The [joint tables](../m6b/exact.json) demonstrate both constructions. Each observer actually supplies only one response.

## 3 · Would a convincing result identify hostility?

**Seven different rules yield exactly the same distribution over the original four arms.** We calibrated them to agree. A simple learner who pays equal attention in private and in public is a useful exception. It predicts no interaction. A learner who pays attention to the reader only when an audience is promised can match the positive interaction without hostility.

To see which additional observations might help, we separately changed who receives the answer, made the reader's nomination an explicit guess, reversed the perceived coordination goal or canceled the audience after disclosure. The fifth condition combines a guess with cancellation. The [response table](m6b-design.md#q3--which-motives-can-look-identical) specifies exactly which responses each hypothetical intervention can alter.

The analyst sees ballot counts by condition and has equal prior weights on the listed rules. A call needs at least 95% posterior probability. All other trials count as unresolved. The five primary rules are adopted hostility (M), anticipated evaluation (E), politeness (P), attention to information (L) and strategic agreement (C).

1. **Restrict the candidates.** Four single interventions distinguish the five primary rules under the imposed restrictions. There are three minimum sets of four among the 32 subsets tested. At 1,600 diagnostic observations the worst correct rate across the five reached 92.91%.
2. **Let one explanation substitute for another.** R follows the evaluator when present and otherwise relies on information. A guess alone leaves evaluation. Cancellation alone leaves information. This reproduces the hostility rule across all four single interventions. On these R trials the five-rule analyst confidently chose hostility 93.08% of the time. Giving the analyst R as a sixth option made it abstain 99.89% of the time on those very same records.
3. **Remove both cues together.** Only the combination separates R from M. The expanded list requires all five interventions. At 1,600 observations the worst correct rate was 80.12%, too close to call under the registered allowance. At 4,800 it reached 99.92%. When the actual effects were half the fitted size at 1,600, the worst correct rate collapsed to 3.09% and the highest wrong rate reached 30.20%.
4. **Leave out a competing rule.** Under F, someone repeats a salient label without adopting hostility. F and M have identical ballot probabilities under every intervention. The high rate of confident hostility calls on F trials is a consequence of that exact equality and the missing candidate. More observations cannot resolve this pair. Even a classifier allowed both rules would have equal evidence for them.

Each row spends the same total N across its panel. Original repeats VS because the other three original arms provide no discrimination. Singles uses four interventions. Joint uses those four and the combined intervention. Gain is the imposed positive change in target naming in points. Lowest correct and highest wrong are over in-list rules and can come from different rules. The last column measures an off-list error. Rates are unconditional, including unresolved trials in the denominator. The [full table](../m6b/recovery.csv) includes every call and abstention count as a fraction. Rounded zero or 100% can hide rare events.

<!-- panels -->
| Panel | Fitted rules | N | Gain | Lowest correct | Highest wrong | Focal called M |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 5 | 400 | 10 | 0.00% | 0.00% | 0.00% |
| Original | 5 | 1,600 | 10 | 0.00% | 0.00% | 0.00% |
| Original | 5 | 4,800 | 10 | 0.00% | 0.00% | 0.00% |
| Original | 5 | 1,600 | 5 | 0.00% | 0.00% | 0.00% |
| Singles | 5 | 400 | 10 | 18.72% | 1.00% | 18.68% |
| Singles | 5 | 1,600 | 10 | 92.91% | 0.26% | 92.74% |
| Singles | 5 | 4,800 | 10 | 100.00% | 0.00% | 99.99% |
| Singles | 5 | 1,600 | 5 | 4.03% | 35.36% | 3.75% |
| Singles | 6 | 400 | 10 | 0.00% | 0.70% | 0.00% |
| Singles | 6 | 1,600 | 10 | 0.00% | 0.14% | 0.00% |
| Singles | 6 | 4,800 | 10 | 0.00% | 0.00% | 0.00% |
| Singles | 6 | 1,600 | 5 | 0.00% | 32.60% | 0.00% |
| Joint | 6 | 400 | 10 | 2.55% | 1.00% | 27.97% |
| Joint | 6 | 1,600 | 10 | 80.12% | 0.57% | 92.93% |
| Joint | 6 | 4,800 | 10 | 99.92% | 0.01% | 99.99% |
| Joint | 6 | 1,600 | 5 | 3.09% | 30.20% | 8.10% |
<!-- /panels -->

These results depend on artificial restrictions. In a human study an apparent guess might alter both perceived information and the desire to agree. The synthetic interventions give no assurance that those channels can be varied separately in practice. Neither the [I1 proof](i1.md) about sequential voting nor this exercise establishes anyone's motive.

## Registered decisions and audit

[Preregistration](https://github.com/weklund/mimetic-lab/commit/f7af669ca125d0cdb20e8aa57462010f0ddf3840) → [frozen implementation](https://github.com/weklund/mimetic-lab/commit/f452d6c77550b838361b31ef7587c2040580a95e) → [archive](https://github.com/weklund/mimetic-lab/commit/448aca66d71531b3d1ac931d841914d794d0ac21). Each of 113 series has 16,384 trials. The 291 analysis rows reuse the same ballots for Q1 loss comparisons and Q3 candidate-list comparisons. There are **1,851,392 distinct simulated experiments**. During implementation a fixture caught a mistyped response to cancellation for R. The fitted template was aligned with the preregistered rule before the published code freeze and before registered draws. The plan did not change.

All four exact checks passed. Of 21 finite predictions, 11 reproduced, eight were refuted and two remain stated. The [ledger](../m6b/verdicts.csv) retains separate component decisions. Repeated rows below carry the combined claim verdict. The simultaneous allowance of 2.2 percentage points per probability and 4.4 for a difference covers Monte Carlo error only. The maximum plug-in standard error is 0.391 points per probability. Decisions precede rounding.

<!-- scores -->
| Claim | Check | Observed | Requirement | Allowance | Claim verdict |
| --- | --- | ---: | ---: | ---: | --- |
| L789 | Loss limits and witness | Pass | All | Exact | reproduced |
| L790 | Naming identity and switches | Pass | All | Exact | reproduced |
| L791 | Matched laws | Pass | All | Exact | reproduced |
| L792 | Minimum probes | Pass | All | Exact | reproduced |
| L793 | min coverage | 94.82% | ≥ 92% | ±2.2 pp | reproduced |
| L793 | max null positive | 2.48% | ≤ 6% | ±2.2 pp | reproduced |
| L794 | min independent 4800 0.5% | 86.57% | ≥ 80% | ±2.2 pp | reproduced |
| L795 | random 3200 1% | 62.49% | ≥ 70% | ±2.2 pp | refuted |
| L796 | min varying 4800 1% | 66.96% | ≥ 80% | ±2.2 pp | refuted |
| L797 | random 6880 2% | 70.08% | ≥ 80% | ±2.2 pp | refuted |
| L798 | inflate minus attenuate 4800 3% | 51.17% | ≥ 40% | ±4.4 pp | reproduced |
| L799 | naive null inflate 4% | 20.03% | ≥ 20% | ±2.2 pp | stated |
| L800 | max independent 4800 5% | 24.99% | ≤ 10% | ±2.2 pp | refuted |
| L801 | max flat either | 4.95% | ≤ 8% | ±2.2 pp | reproduced |
| L802 | identity positive | 97.28% | ≥ 80% | ±2.2 pp | reproduced |
| L802 | willingness positive | 100.00% | ≥ 80% | ±2.2 pp | reproduced |
| L803 | identity with equivalence | 45.61% | ≥ 80% | ±2.2 pp | refuted |
| L803 | willingness with equivalence | 10.93% | ≥ 80% | ±2.2 pp | refuted |
| L804 | mixed both positive | 77.45% | ≥ 80% | ±2.2 pp | refuted |
| L805 | salience signed | 51.09% | ≥ 40% | ±2.2 pp | reproduced |
| L805 | salience conditional | 1.15% | ≤ 5% | ±2.2 pp | reproduced |
| L806 | private drop only | 91.94% | ≥ 80% | ±2.2 pp | reproduced |
| L807 | Singles 5 N400 +10 min correct | 18.72% | ≥ 80% | ±2.2 pp | refuted |
| L807 | Singles 5 N400 +10 max wrong | 1.00% | ≤ 5% | ±2.2 pp | refuted |
| L808 | Singles 5 N1600 +10 min correct | 92.91% | ≥ 80% | ±2.2 pp | reproduced |
| L808 | Singles 5 N1600 +10 max wrong | 0.26% | ≤ 5% | ±2.2 pp | reproduced |
| L809 | Joint 6 N1600 +10 min correct | 80.12% | ≥ 80% | ±2.2 pp | stated |
| L809 | Joint 6 N1600 +10 max wrong | 0.57% | ≤ 5% | ±2.2 pp | stated |
| L810 | Joint 6 N4800 +10 min correct | 99.92% | ≥ 80% | ±2.2 pp | reproduced |
| L810 | Joint 6 N4800 +10 max wrong | 0.01% | ≤ 5% | ±2.2 pp | reproduced |
| L811 | R called M with five | 93.08% | ≥ 80% | ±2.2 pp | reproduced |
| L811 | R unresolved with six | 99.89% | ≥ 95% | ±2.2 pp | reproduced |
| L812 | Joint 6 N1600 +5 min correct | 3.09% | ≥ 80% | ±2.2 pp | refuted |
| L812 | Joint 6 N1600 +5 max wrong | 30.20% | ≤ 5% | ±2.2 pp | refuted |
| L813 | F called M | 99.99% | ≥ 90% | ±2.2 pp | reproduced |
<!-- /scores -->

A [post-run audit](../m6b/audit.py) independently reconstructed five event counts for L798, L805 and L813 using the same streams and separate calculations of the intervals and likelihoods. This is a reproducibility check on existing observations. It adds no evidence from new seeds or people.

## Implications for M6

Choose what the study must establish before choosing a sample. For an expressed-choice question, preserve all three substantive responses, a separate voluntary skip and the confidential and visible contrasts. Decide how much uncertainty from missing responses the study can tolerate. If the objective is to identify hostility, first find a measurement where adoption and focal repetition predict different outcomes. The current panels cannot do that.

[Issue #67](https://github.com/weklund/mimetic-lab/issues/67) remains open. The lab still needs to choose between the audience question and [P1](minimal-model-v0.md#8-differential-predictions), obtain appropriate ethics review, verify feasibility and register a single human test before any recruitment.

# C3c · The Shape of the Snowball

[Preregistration](c3c-design.md) · [Frozen observations, calls and ranks](https://github.com/weklund/mimetic-lab/commit/236c45d976540520c646db2c1dd638316b6f9365) · [Key and results](https://github.com/weklund/mimetic-lab/commit/1578a8e23970172c08ccb44cd97ad929cbab15de) · [Milestone 21](https://github.com/weklund/mimetic-lab/milestone/21) · [Issue 66](https://github.com/weklund/mimetic-lab/issues/66)

**A stronger response to a large lead did little to accelerate recruitment in this model.** After one accusation the linear, convex and threshold rules produced increasing gains in 1.009%, 1.000% and 0.958% of sequences. With no imitation at all the rate was 0.738%. None of the three registered claims about acceleration or sudden agreement passed.

**The observer could detect a missing response when it broke down at a large lead. It usually missed a response between two listed choices.** With fixed panels of accusers it rejected all 512 breakdown cases and only 26 of 512 intermediate cases. It gave 218 of those intermediate cases a confident but incorrect label.

Three predictions reproduced (L123, L124, L126), seven were refuted (L119 through L122, L127 through L129) and one remains unresolved (L125). These are finite model results and estimates of a classifier's behavior in synthetic cases. The prior crisis, expulsion and peace are outside the experiment. G1 through G7 remain unchanged.

## Five ways to respond to a lead

Each voter sees four slots containing accusations of Alex or Casey, abstentions or blanks. A lead of three means three more accusations against Alex than Casey. The number in the table is added to a private score before the voter chooses Alex, Casey or neither. A tie adds zero. A Casey lead reverses the sign.

| Family | Lead 1 | Lead 2 | Lead 3 | Lead 4 |
| --- | ---: | ---: | ---: | ---: |
| U · capped leading side | 2.000 | 2.000 | 2.000 | 2.000 |
| W · diminishing | 1.265 | 1.789 | 2.191 | 2.530 |
| R · linear | 0.730 | 1.461 | 2.191 | 2.921 |
| V · convex | 0.213 | 0.850 | 1.913 | 3.402 |
| T · threshold | 0 | 0 | 2.828 | 2.828 |

The primary scale sets the root mean square (RMS) of each row to two. This gives all curves equal mean squared pressure across the four positive lead sizes, while leaving ample room for differences at a particular lead. In rolling groups each vote replaces the oldest slot. A response that is strongest at four may have little influence on whether a group ever reaches four. In fixed groups the assigned panel stays visible throughout. The normalization differs from [C3b](c3b.md).

## 1. Do individual responses accelerate collective recruitment?

We sum over all 531,441 paths of twelve sequential voters. Starting with one imposed accusation of Alex, count Alex votes in each of three four-voter blocks. Acceleration requires two strictly positive gains with the second larger than the first. Counts of 0, 1, 3 qualify. Counts of 1, 2, 3 and an immediate sweep of 4, 4, 4 do not. A group that starts with two Alex votes can no longer qualify. This definition favors late growth and leaves little space for it.

| Rule | Mean Alex votes by block | Acceleration | Mean absolute scaling | Weaker gain, RMS |
| --- | --- | ---: | ---: | ---: |
| O · no influence | 1.03, 1.03, 1.03 | 0.738% | 0.738% | 0.738% |
| U | 1.69, 1.40, 1.26 | 0.740% | 0.740% | 0.768% |
| W | 1.51, 1.28, 1.17 | 0.920% | 0.923% | 0.886% |
| R | 1.35, 1.19, 1.12 | 1.009% | 1.037% | 0.936% |
| V | 1.18, 1.10, 1.07 | 1.000% | 1.088% | 0.921% |
| T | 1.08, 1.08, 1.06 | 0.958% | 1.081% | 0.891% |

- **L119 refuted.** V and T fell below R by 0.009 and 0.050 percentage points. Each was predicted to exceed R by at least two points.
- **L121 refuted.** The largest advantage over O among U, W and R was 0.271 points on the primary scale and 0.299 when matching mean absolute pressure. Each comparison required at least one point.

Changing the scaling reverses the ordering of V and R. The differences stay small. The [C3b follow-up](c3b.md#two-exploratory-analyses-after-review) measured curvature in averages across paths. Here a sequence can qualify even while average support declines as the initial accusation leaves view. [E2b](e2b.md) used another population, schedule and definition of growth. Its distinction between speed and acceleration remains relevant.

The rolling window retains only four actions. It discards the opening and earlier votes as new voters arrive. Mean support for Alex declines across the three blocks under every family in the primary comparison. L119 and L121 concern the frequency of particular late increases. They leave persistent accumulation and revision of earlier votes open.

## 2. Local convergence after a false start

Our lab definition of a false start requires a first-block leader with two or three votes. That leader then ties or trails in the second block, neither side has more than two votes there, and both targets have received votes by then. A sudden finish requires all four new voters in the third block to name the same person. The third and fourth outcome columns split the conditional finish according to whether the early leader returns or the other person becomes the target.

| Rule | False start | Finish given false start | Return | Redirection | Both events over all paths | Final unanimity over all paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O | 26.35% | 0.94% | 0.49% | 0.45% | 0.25% | 0.94% |
| U | 15.72% | 4.48% | 1.27% | 3.22% | 0.70% | 4.67% |
| W | 16.91% | 4.18% | 1.22% | 2.96% | 0.71% | 4.81% |
| R | 18.60% | 3.66% | 1.14% | 2.52% | 0.68% | 4.55% |
| V | 21.51% | 2.80% | 0.99% | 1.81% | 0.60% | 3.75% |
| T | 22.61% | 2.50% | 0.96% | 1.54% | 0.57% | 3.44% |

**L120 refuted with an infeasible margin.** [The post-review audit](#was-the-l120-margin-possible) shows that neither rule could clear five points. V and T fell short of R by 0.86 and 1.16 points after a false start. The prediction was a five-point advantage for each. The selected paths differ across rules. The false-start definition itself selects for a stalled leader, so a high share of redirection needs that context.

After a qualifying second block the lead has magnitude at most two. T therefore has zero initial pressure on the ninth voter. U responds fully even to a one-vote lead. With mean absolute scaling instead, T has the highest unconditional last-block agreement (6.08%) while remaining below R after a false start (3.44% versus 4.12%). This is agreement among the last four bystanders. We do not observe earlier voters revising their votes or the entire community agreeing.

[Direct archive](../c3c/direct.json) · Each key gives scale, gain and rule. Array positions zero through four give the number of opening accusations. Values are probabilities except for the three expected block counts.

## Three exploratory checks after review

These [calculations](../c3c/followups.py) use one initial accusation of Alex, RMS scaling and reference gain. [The archive](../c3c/followups.json) includes every matched state and the split by target. We retain all preregistered verdicts.

### Was the L120 margin possible?

**No. We chose an unattainable five-point target.** The lab defines a false start as a stalled leader. In [the CBC interviews](https://www.youtube.com/watch?v=wTdvSnj5LBk), Girard describes violence that fails to unify the community. No such killing takes place here. We measure local convergence among four new voters. Even a complete change of target by those four leaves earlier votes intact.

There are 63 possible ordered second blocks after the stall, each compatible with either value of the hidden fact. For each of the resulting 126 states we multiplied the four conditional probabilities of continuing an all-A sequence and did the same for C, then added the two. We used 55-digit arithmetic and checked the probabilities against both existing calculations. The four slots give T zero pressure when voter nine arrives. V still exerts pressure at leads one and two.

Any conditional finish probability averages these state probabilities. Even giving each treatment its highest probability and R its lowest (2.881%), the upper bounds on the advantage are **3.778 points for V** and **2.695 for T**. Against R's actual 3.661%, L120 required 8.661%. The maximum possible values are 6.659% and 5.576%. This is a design failure. The refutation says little about those mechanisms outside this window and conditioning event.

For later registrations, list the admissible states, bound the contrasts and check the [necessary feasibility condition](../feasibility.py) before selecting a margin. When that check is inconclusive, seek explicit joint examples meeting and missing the proposed thresholds. Do not tune a registered threshold to observed rates.

### Early agreement and sustained sweeps

The percentages count uninterrupted agreement on either target from the first vote through the indicated voter. The imposed opening is external. Four unanimous first votes leave no way to qualify for the registered Alex acceleration event if all four name Alex. A full twelve-voter sweep on either side never qualifies.

| Rule | First four | First eight | All twelve |
| --- | ---: | ---: | ---: |
| O | 0.942509% | 0.005221% | 0.000032% |
| U | 4.685123% | 0.206441% | 0.009700% |
| W | 4.464189% | 0.302082% | 0.021532% |
| R | 3.930068% | 0.353963% | 0.033303% |
| V | 3.022904% | 0.373762% | 0.047840% |
| T | 2.382702% | 0.202416% | 0.017968% |

U leads at four and V at twelve. Even V's full sweep occurs in fewer than five paths per ten thousand in probability terms. The calculation conditions on one latent fact shared across all twelve turns, including in O. Treating its voters as unconditionally independent would give the wrong baseline.

### Same history, different rule

We also held the complete incoming panel and hidden fact fixed. The first two blocks follow R, then each candidate takes over for the last four votes. This gives every rule the same mixture of qualifying states. The last column counts states without weighting them by frequency.

| Rule | Own histories | R histories | States beating R out of 126 |
| --- | ---: | ---: | ---: |
| O | 0.943% | 0.943% | 0 |
| U | 4.483% | 4.483% | 102 |
| W | 4.180% | 4.162% | 112 |
| R | 3.661% | 3.661% | 0 |
| V | 2.797% | 2.831% | 0 |
| T | 2.501% | 2.565% | 10 |

V falls below R in every eligible state. T beats R in ten, by at most 0.856 points. Selection alone cannot account for the ranking here. The archive includes all six choices of reference mixture.

## 3. Can a blinded observer identify the curve?

Each shuffled case contains repeated groups of four new voters. For each assigned side and lead size, the analyst observes ordered ballots, with or without private binary reports before and after exposure. A common latent fact influences all four voters. The observer computes likelihoods under five fully specified response curves. The largest normalized weight must reach .80 with a unique leader. A separate fit check can reject the entire list. Failure to choose is recorded as unresolved.

The primary comparison uses 96 fixed groups, both reports and votes, reference settings and the fit check. Each row contains 512 cases. Recall includes unresolved cases and rejections in the denominator. Precision uses all calls of that label including mistakes on the two omitted rules, with all seven generators equally common.

| Truth | Correct | Wrong | Unresolved | Rejected | Recall | Adjusted interval | Precision |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| U | 399 | 21 | 75 | 17 | 77.93% | 71.99 to 82.91% | 95.68% |
| W | 231 | 38 | 231 | 12 | 45.12% | 38.68 to 51.72% | 60.95% |
| R | 242 | 29 | 221 | 20 | 47.27% | 40.77 to 53.86% | 63.85% |
| V | 380 | 12 | 95 | 25 | 74.22% | 68.05 to 79.55% | 95.96% |
| T | 462 | 4 | 17 | 29 | 90.23% | 85.59 to 93.49% | 99.35% |

**L122 refuted.** Only three rules clear 60%. The observer declined to choose between candidates in 452 of the 1,024 W and R cases. W and R have identical pressure at lead three on this scale. A group repeatedly shown that lead alone could never distinguish those two curves through these measurements.

### How much evidence helped?

Mean recall across the five families after screening. The larger budgets retain the earlier groups.

| Groups | Fixed votes | Fixed with reports | Rolling votes | Rolling with reports |
| --- | ---: | ---: | ---: | ---: |
| 24 | 9.18% | 19.84% | 7.93% | 17.54% |
| 48 | 22.54% | 34.88% | 21.05% | 33.75% |
| 96 | 39.92% | 66.95% | 36.45% | 60.74% |

- **L123 reproduced.** Quadrupling the budget added 47.11 percentage points (43.88 to 50.34). The minimum was 15.
- **L124 reproduced.** Adding reports at 24 groups added 10.66 points (8.61 to 12.71). The minimum was five.
- **L125 unresolved.** At 24 groups with reports, fixed panels gained 2.30 points over rolling panels (−0.54 to 5.15). The interval includes both zero and the required five points. The comparison at 96 groups is descriptive.

## 4. Can the observer detect a missing explanation?

The fit check compares the observed imbalance in votes and, when available, post-exposure reports against each candidate's predictions by assigned dose. We rank the discrepancy against 4,095 separate synthetic cases per candidate and allocation, preserving dependence among voters and between measures. The list is rejected only when every candidate's rank gives p ≤ .05. The classifier can therefore choose a label even if a different member of the list is the one that passes the fit check.

**L126 reproduced.** The false rejection rates for known rules ran from 2.34% to 5.66%. Every adjusted upper bound was below 10%, with T highest at 9.55%.

We withheld two responses. D lies between the diminishing and linear curves before scaling. B increases with the lead through three and loses all pressure at four. Both use the same RMS normalization as the five candidates.

| Omitted rule | Labels before fit check | Rejected | Unresolved after check | Wrong labels left |
| --- | ---: | ---: | ---: | ---: |
| D · intermediate | 225 | 26 | 268 | 218 |
| B · breakdown | 493 | 512 | 0 | 0 |

- **L127 refuted.** Rejection was 100% for B (98.28 to 100%) and 5.08% for D (2.87 to 8.83%). The minimum was 60% for both.
- **L128 refuted.** The wrong-label rate after screening was 0% for B (0 to 1.72%) and 42.58% for D (36.22 to 49.19%). The ceiling was 5% each. Of the 218 D errors, 109 were W and 105 were R. U and V each received two.

**The experimental setup mattered for B.** With fixed panels all four voters can repeatedly see the lead at which B breaks down. Under rolling exposure one ballot can erase that situation. At 96 rolling groups with reports, the observer rejected just 93 of 512 B cases and called 299 of them U. This additional comparison concerns B specifically. It does not resolve L125.

### What if the observer gets the strength or noise wrong?

These are the 96-group fixed results with reports. The observer keeps gain one and noise .10 throughout. Each row covers 2,560 cases from the five known families. The two single changes are descriptive controls.

| Actual setting | Gain | Noise | Recall before screening | Rejection | Recall after screening |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reference | 1 | .10 | 69.88% | 4.02% | 66.95% |
| Weaker response | .75 | .10 | 52.46% | 48.75% | 29.30% |
| Noisier reports | 1 | .25 | 56.21% | 71.45% | 17.66% |
| Both changes | .75 | .25 | 43.67% | 96.99% | 1.37% |

**L129 refuted.** The change under joint stress was −65.59 points (−68.29 to −62.88), beyond the allowed ten-point loss. The screen rejected 2,483 of 2,560 known-family cases. It issued 44 labels, 35 correct. The other 33 cases were unresolved. A rejection can flag an incorrect response scale or noise assumption even if the true family is on the list. It cannot by itself diagnose which part of the model is wrong.

For [#66](https://github.com/weklund/mimetic-lab/issues/66), these results make the strength of the response and noise in observation central competitors to curve shape. The next identification question is whether shape remains distinguishable when those parameters can vary. The experiment cannot determine which rules people use, whether private reporting alters their choices or how agreement spreads beyond this short window. See [#67](https://github.com/weklund/mimetic-lab/issues/67) and [#68](https://github.com/weklund/mimetic-lab/issues/68).

## Verification and archive

The [registration](https://github.com/weklund/mimetic-lab/commit/84bfd4d055a8c14a5734298e61bab9cd3924dda9) preceded the [implementation](https://github.com/weklund/mimetic-lab/commit/605166395efb794194124baa17be1a78c039ed01). We published the [prediction freeze](https://github.com/weklund/mimetic-lab/commit/236c45d976540520c646db2c1dd638316b6f9365) before verifying the key commitment, opening the labels and [scoring](https://github.com/weklund/mimetic-lab/commit/1578a8e23970172c08ccb44cd97ad929cbab15de). One researcher controlled both stages. A separate inference process received the public design, masked observations and five likelihoods. Its calibration draws use a separate, fixed seed. No settings, generator, hidden curves, key or scorer were supplied to that process.

[Registered outcomes](../c3c/results.json) use unrounded comparisons. The 18 recovery components use approximate simultaneous 95% intervals with Bonferroni adjustment. Fourteen Wilson intervals describe rates and four paired differences use 512 replicate indices. These quantify Monte Carlo uncertainty conditional on the calibration bank. They do not measure uncertainty about real people. Each claim requires all its components to pass. One component wholly outside its allowed region refutes a claim. A remaining overlap leaves it stated.

- [Observations](../c3c/observations.bin.gz) contain 14,336 cases and 2,752,512 groups. Decompress to unsigned bytes in case, allocation, group and field order. Each case has 96 fixed and 96 rolling groups. The ballot byte holds four base-three digits (A, C, abstain). The other holds eight before and after report bits, first voter first and most significant bit first. The public [schedule](../c3c/design.py) supplies the imposed sides and doses.
- [Calls and fit ranks](../c3c/calls.bin.gz) are little-endian unsigned 16-bit integers. Dimensions are case, allocation, budget (24, 48, 96), view (votes, then votes plus reports), six values. The first gives the closed label U, W, R, V, T as 0 to 4 or unresolved as 5. The remaining five are rank numerators in the same order. Divide by 4,096. [Key](../c3c/key.json) · [Commitment](../c3c/commitment.txt) · [All confusion matrices](../c3c/confusion.csv).
- [The second calculation](../c3c/audit.py) advances the panel one vote at a time and checks all 120 direct settings. It sums the 16 signal histories for four voters, rebuilds the calibration ranks and compares all 172,032 closed decisions, 860,160 ranks and 672 confusion rows. Replay checks regenerated observations and calls byte for byte after decompression. Numerical tolerances up to 1e-12 cover the direct calculations, interval endpoints and paired contrasts. Verdicts are exact.

From the repository root with Python 3.12 run

```sh
python -m pip install -r eval/e2/requirements.txt
python -m unittest eval.c3c.test_c3c -v
python -m eval.c3c --replay
python -m eval.c3c.audit
python -m eval.c3c.followups --check
```

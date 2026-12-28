# M6f · After the File Closes

[Milestone 47](https://github.com/weklund/mimetic-lab/milestone/47) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Preregistration](m6f-design.md) · [Decisions](../m6f/verdicts.csv) · [Replay](../m6f/README.md)

**When the reader learns the task matters.** In [M6e](m6e.md) two rules made identical predictions. A reader could defend a position already taken, or the prospect of giving an answer could change how closely the reader studied a name. Here we hide the task until the file disappears. That separates the two specified rules. A third rule, rehearsing the name after the instruction, still matches commitment on every observation.

**Neither design cleared the feasibility requirements.** With 25,600 simulated observers, even the clean timing design detected its reference effect in only 72.14% of trials. The simpler audience comparison detected its reference effect every time with complete responses, falling to 75.27% under combined stress. The required rate was at least 80% in every specified positive scenario, with a separate limit on false positives.

These are results about assigned probability laws. The [Lean proof](../../lean/SackTheorem/MissingResponse.lean) establishes a mathematical limit on inference from incomplete responses. No people took part. L774, the proposed audience prediction in people, stays untested.

## 1. Does the effect survive a delayed prompt?

A booking disappears. A reader nominates one coordinator. We show or hide that selection while keeping the case facts fixed. Observers know the possible tasks. In one group the instruction comes before reading. In another it comes after the file closes. They either read without giving an initial answer, report the selection from memory (T), or give their own private judgment (J). Reporting that a name was hidden or forgotten is allowed. After a delay everyone receives a neutral record or strong evidence favoring the nominee's innocence, then privately names either coordinator or withholds judgment.

Measure how much showing the selection changes the fraction naming the assigned target. Let **N** be this disclosure effect after a neutral record and **S** the effect after a strong challenge. The primary contrast is **C = Sⱼ Nₜ − Sₜ Nⱼ** with a late instruction. When both neutral effects are positive, its sign compares the proportions of influence retained. The read-only group supplies additional unadjusted comparisons.

Take the commitment rule. The neutral gains are 10 points after a judgment and 8 after transcription. Under challenge they become 8 and 1.6 points. The retained shares are 80% and 20%, so C = .08 × .08 − .016 × .10 = **.0048** in squared probability units. The early attention rule starts with exactly those numbers. A late prompt leaves its gains after challenge at 2 and 1.6 points. Both tasks retain 20%, giving **C = 0**.

We require both estimated neutral effects above two points with positive variances and 95% normal half-widths at most four points. The gate prevents unstable comparisons near zero. Rates include every trial, including those that fail this check. Here and in section 2, n is **6,400 per arm**. Each full diagnostic trial uses 48 arms and three separate probes, or 326,400 synthetic observers.

<!-- first -->
| Rule | Early | Late | Early minus late | Late gate failed | J minus read | T minus read |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Commitment (I) | 99.98% | 99.90% | 2.27% | 0.00% | 100.00% | 8.47% |
| Initial attention (A) | 99.90% | 2.34% | 98.73% | 0.00% | 21.34% | 8.98% |
| Rehearsal (H) | 99.93% | 99.95% | 2.61% | 0.00% | 100.00% | 8.50% |
| Leaked prompt (G) | 100.00% | 39.77% | 86.94% | 0.00% | 91.82% | 9.20% |
| Retrieval (D) | 99.95% | 99.93% | 2.15% | 0.00% | 100.00% | 8.52% |
| Silent judgment (P) | 65.53% | 64.21% | 2.47% | 0.00% | 100.00% | 29.42% |
| Weak transcription (W) | 7.08% | 6.20% | 0.00% | 88.57% | 100.00% | 0.00% |
| Equal retention (N) | 2.32% | 2.56% | 2.29% | 0.00% | 21.92% | 8.91% |
<!-- /first -->

The early and late columns test positive C. The next column directly tests whether early C exceeds late C. The last two compare the late strong disclosure effects with reading alone.

* **The direct timing comparison works under its assumptions.** Under initial attention, mean early minus late C was .004839 with a mean normal half-width of .002272. The direct test detected the difference in 98.73% of trials. Under commitment the mean was −.000022 with a mean half-width of .002653 and 2.27% positive calls. These widths summarize uncertainty within experiments. They are not uncertainty intervals on the simulation means.
* **Raw naming can move under equal retention.** Initial attention gave a positive J minus read test in 21.34% of late trials, even though the retained shares were equal. The adjusted test gave 2.34%. The difference comes from unequal neutral gains.
* **A weak initial response changes what we can learn.** At 400 per arm all commitment trials failed the late gate. At 1,600 the positive rate of 73.29% was too close to the 70% target to decide L880. Even at 6,400 a partly formed silent judgment reduced detection to 64.21%, refuting the 80% prediction in L884. Its weak-transcription component remained unresolved at 88.57% insufficient leverage.

These are group comparisons. We do not observe an individual's change of mind. A task-specific effect arising after the file closes can rule out the specified reading-only explanation only when assignment was unpredictable and later processing really is shared under that explanation.

[All 384 arm laws](../m6f/cells.csv) · [Population effects](../m6f/contrasts.csv) · [Estimated effects and widths](../m6f/estimates.csv)

## 2. What else could produce that result?

With early instructions, five rules give the same distributions as commitment, counting commitment itself. Adding the ordinary late condition leaves three. A reader could take a position, rehearse a name after being prompted, or more easily retrieve a name when asked for a judgment.

To distinguish those possibilities, we restore access to the file after a late instruction or add a competing memory task during the delay. Separate observers guess their task before the late reveal or attempt recall with and without load. We never restrict the main comparison to successful recall.

The first two columns are positive tests of differences in C. The remaining columns use a separate compatibility test. Every candidate has to fit all 48 target frequencies and all three probes within 2.5 percentage points at this budget. “Only I and H” is a subset of multiple. No wrong singleton occurred at this budget.

<!-- second -->
| Rule | Reopen minus late | Late minus load | Correct alone | Multiple | Only I and H | Empty |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Commitment (I) | 2.25% | 67.99% | 0.00% | 99.90% | 77.22% | 0.10% |
| Initial attention (A) | 98.63% | 2.12% | 99.90% | 0.00% | 0.00% | 0.10% |
| Rehearsal (H) | 2.59% | 67.41% | 0.00% | 99.90% | 76.66% | 0.10% |
| Leaked prompt (G) | 85.84% | 12.11% | 99.85% | 0.00% | 0.00% | 0.15% |
| Retrieval (D) | 0.00% | 98.51% | 99.85% | 0.00% | 0.00% | 0.15% |
| Silent judgment (P) | 1.98% | 19.92% | 80.30% | 19.68% | 0.00% | 0.02% |
| Weak transcription (W) | 8.08% | 0.00% | 99.85% | 0.00% | 0.00% | 0.15% |
| Equal retention (N) | 2.47% | 2.34% | 99.95% | 0.00% | 0.00% | 0.05% |
<!-- /second -->

**Restored access.** Reopening brought back the advantage under attention. The reopen-minus-late test was positive in 98.63% of trials. Under the retrieval rule it moved in the opposite direction, from .0048 to zero at population precision. The estimated difference was −.004800 with mean half-width .002271. The registered positive-direction test consequently recorded zero calls. The sign of the estimate matters.

**Memory load.** Retrieval lost its advantage under load, and 98.51% of trials detected a positive late-minus-load contrast. Commitment also gave 67.99% positive calls. The identity C = Nⱼ Nₜ × (Sⱼ/Nⱼ − Sₜ/Nₜ) explains why. Its retained shares remain 80% and 20%, while the neutral gains shrink from 10 and 8 points to 8 and 4. C falls from .0048 to .00192. A drop in C alone cannot establish a change in relative retention.

**Advance knowledge.** When a quarter of assignments leaked, a diagnostic group could guess the task correctly 62.5% of the time. At 1,600 per arm the advance test detected this in all trials and gave 2.78% positive calls without leakage under A. At 6,400, leakage alone gave 39.77% positive late C calls. This refutes the predicted 60% floor in L888 while exposing a substantial risk of misinterpretation.

**An exact tie.** Commitment and rehearsal agree on all three response probabilities in every arm and all three probes. They must enter and leave the compatible set together at any sample size. At 6,400 the set contained precisely these two in 77.22% of commitment trials and 76.66% of rehearsal trials. Other rules could still fit as well. L890 failed its 85% target even though the exact tie held. High recovery for attention and retrieval depends on the specified candidates and probe probabilities. It does not establish a psychological motive.

[Exact matches and probes](../m6f/matches.csv) · [All budgets, directions and frequencies](../m6f/rates.csv)

## 3. What can the same budget resolve?

The core timing study buys 16 groups, crossing early or late, T or J, neutral or strong, and shown or hidden. The read-only, reopening, load and probe groups above are separate diagnostics. The [M6a audience comparison](m6a.md) buys four groups with one judgment each. Its effect is the difference between the visible and confidential disclosure effects. Each design gets the same total number of observers and uses the same planning conventions. The source stress here nests groups of 16 within arms. M6a used a different paired source layout.

The reference effects are a 60-point retention gap for timing and a ten-point difference in disclosure effects for audience. They are modeling choices on different scales. Smaller effects halve the retention gap or the audience interaction. The mixture combines commitment and attention equally, or the audience reference and null equally.

![At 25,600 observers timing falls short in all six required positive scenarios. Audience falls short under combined stress.](../m6f/feasibility.svg)

All columns below show the fraction of positive calls out of 4,096 trials. Sample sizes are **totals per trial**. The null row measures false positives.

<!-- budgets -->
| Scenario | Timing 6,400 | Audience 6,400 | Timing 25,600 | Audience 25,600 | Timing 102,400 | Audience 102,400 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Reference | 0.00% | 98.41% | 72.14% | 100.00% | 99.93% | 100.00% |
| Half effect | 0.00% | 54.93% | 32.79% | 98.83% | 87.70% | 100.00% |
| Null | 0.00% | 2.32% | 2.00% | 2.76% | 2.86% | 2.69% |
| Mixture | 0.00% | 55.37% | 31.45% | 98.46% | 88.99% | 100.00% |
| Display failures | 0.00% | 87.18% | 46.61% | 100.00% | 97.63% | 100.00% |
| Shared source | 0.00% | 98.14% | 67.07% | 100.00% | 99.90% | 100.00% |
| 1% loss | 0.00% | 90.45% | 7.96% | 100.00% | 42.29% | 100.00% |
| 3% loss | 0.00% | 32.28% | 0.00% | 86.43% | 0.00% | 100.00% |
| Unequal loss | 0.00% | 65.09% | 0.05% | 99.63% | 0.00% | 100.00% |
| Combined stress | 0.00% | 26.78% | 0.02% | 75.27% | 0.00% | 99.93% |
<!-- /budgets -->

The ceiling was 25,600. We required at least 80% detection for the reference, display failures, shared source, 1% loss, unequal loss and combined stress, plus at most 8% under the null. Both passed the null check. Timing missed all six positive requirements. Audience missed only combined stress. Even its favorable allowance was 79.27%. The difference between the designs under shared sources was 32.93 percentage points.

* **Precision.** Under clean conditions at the ceiling, the timing estimate averaged .004824 with mean half-width .003789. The audience estimate averaged 9.98 points with mean half-width 2.36 points. The 72.14% timing rate misses the 80% screen but leaves the separate 70% prediction L896 unresolved. Half-strength and mixture timing rates differed by just 1.34 points. The 73.29% in section 1 uses an independent stream with extra diagnostic arms.
* **Missing responses.** With 1% loss at the ceiling, timing detection fell to 7.96% although the neutral gate failed in only 9 of 4,096 trials. The mean lower completion endpoint was .001950 against a mean half-width of .004323. At 102,400 observers detection reached only 42.29%, refuting L898. At 3% the population range itself includes zero.
* **Combined stress.** One quarter of shown displays fail. Source groups shift target risk by ±3 points. Loss is 3% when shown and 1% when hidden. The exact lower endpoint becomes −.001925 for timing and +3.275 points for audience. At 102,400 observations audience detection reaches 99.93%. That stress check exceeds the budget in the decision rule. We keep the original cutoff.

### When does missingness first permit zero?

Let a = Sⱼ, b = Nₜ, c = Sₜ and d = Nⱼ. Assume these retained differences lie in [0,1] with C = ab − cd positive. If every arm loses the same fraction m, a retained effect v permits any completed value between (1−m)v−m and (1−m)v+m. The missing groups can all name the target on one side of a comparison and none on the other. The disjoint arms allow all four choices simultaneously.

Set s = a+b+c+d and **t = C/(C+s)**. [L892 in Lean](../../lean/SackTheorem/MissingResponse.lean) proves two statements.

1. Through t, the exact minimum is **(1−m)((1−m)C−ms)**. The lower endpoints for a and b stay nonnegative. The upper endpoints for c and d give their largest product even if a lower endpoint crosses zero. Those four choices attain the bound.
2. Zero is feasible **if and only if m ≥ t** for a missing share in [0,1]. The witness at t remains in the expanding intervals. The minimum formula need not hold beyond the threshold.

The timing example first permits zero at **2/117 ≈ 1.71%**. For the linear audience interaction D, the minimum is (1−m)D−2m. Its ten-point example first permits zero at **1/21 ≈ 4.76%**. These are limits under arbitrary completion at fixed retained rates. They do not imply that random loss changes the actual effect. Unequal loss requires separate limits for each arm. The proof makes no claim about finite-sample coverage.

[Exact thresholds and adjacent corners](../m6f/thresholds.csv) · [All stress bounds](../m6f/budgets.csv) · [Axiom checks](../../lean/SackTheorem/MissingResponseAxiomAudit.lean)

## Supplementary analyses after review

These three analyses interpret the [registered results](../m6f/verdicts.csv). They use the archived laws and counts. No additional trials, revised thresholds or new claim verdicts enter the comparison.

### 1. Can more observations distinguish commitment from rehearsal?

The [48 response distributions](../m6f/cells.csv) and [three probe probabilities](../m6f/matches.csv) coincide under commitment (I) and rehearsal (H). The design samples independent groups. Multiplying the same probabilities gives the same likelihood for every possible record, for any group sizes. This holds even for a classifier using every response category and the probes together.

Suppose the rules are equally likely and a classifier must choose one. Let q be its probability of choosing commitment. Because the records have the same distribution under either rule, q is the same under both. The probability of being correct is **½q + ½(1 − q) = ½**. With unequal prior odds, observing these responses leaves those odds unchanged.

This explains why L885 can hold while L890 fails. More observations can help eliminate a third candidate. Separating the final pair requires an observation for which the two rules predict different probabilities. The tie follows from how these rules were specified. Whether people use either process remains open.

### 2. How close was the audience design to qualifying?

Only the combined-stress component of [L901](../m6f/verdicts.csv) failed. Hold the other components and the 4,096-trial denominator fixed. With the registered four-point allowance, an 80% target is refuted below 76%, inconclusive from 76% up to 84%, and reproduced at or above 84%. The table uses the first whole count at each boundary.

<!-- margin -->
| Combined stress at 25,600 | Positive trials | Change from observed | Rate |
| --- | ---: | ---: | ---: |
| Observed | 3,083 | 0 | 75.27% |
| First inconclusive count | 3,113 | +30 | 76.00% |
| First count meeting the requirement | 3,441 | +358 | 84.01% |
<!-- /margin -->

Even the favorable end of the allowance was 79.27%, about 0.73 percentage points below the target. **Thirty more positive trials would have made the decision inconclusive. Qualifying would have required 358 more.** These are hypothetical changes to outcomes among the same 4,096 trials. They give no estimate of how many additional observers to recruit.

### 3. What can a larger study resolve under combined stress?

Both designs face failed displays, shared sources and unequal missing rates. The [population range](../m6f/budgets.csv) holds the retained response rates fixed and permits every completion of the missing answers. It uses separate limits for each arm because loss differs between shown and hidden records. The last two columns count positive decisions out of 4,096 at each budget.

<!-- stress -->
| Design and units | Population range | Positive at 25,600 | Positive at 102,400 |
| --- | ---: | ---: | ---: |
| Timing, squared probability | [-0.00192482, 0.00703478] | 1 (0.02%) | 0 (0.00%) |
| Audience, percentage points | [3.275, 11.275] | 3,083 (75.27%) | 4,093 (99.93%) |
<!-- /stress -->

**Timing.** The range spans zero even with the retained rates known exactly. Larger groups can estimate those rates more precisely, yet the missing answers still permit either sign. Recovering the sign would require better follow-up, defensible restrictions on missing answers or a different design.

**Audience.** Even the least favorable completion leaves a positive effect of 3.275 percentage points. Quadrupling the budget roughly halved the [mean sampling half-width](../m6f/estimates.csv) from 2.44 to 1.22 points. Detection reached 99.93% under the assumed response law. That larger study exceeds the registered ceiling and leaves L901 refuted. The contrast between designs concerns the sign each can establish on its own scale.

## Platform replay

The report and claim map use the [first macOS ARM64 run](https://github.com/weklund/mimetic-lab/commit/8710460e6598e4f5727dfb1779cbe5294754b9ff). Ubuntu passed the exact checks and flagged a byte mismatch in the sampled rates. We replayed the frozen implementation in a Linux x86-64 container with the pinned NumPy 2.5.5. The first divergent binomial call in each affected stream produced different counts with matching input sizes, probabilities and PCG64 states. This locates the divergence before scoring. It does not identify which underlying platform operation caused it.

The five population tables matched exactly. Across 84 streams, 30 draw digests differed and 46 of 816 event counts moved. The largest change was 53 of 4,096 trials (1.29 percentage points), in the retrieval rule's judgment-minus-read comparison at 400 per arm. Two of 51 decision components had different counts.

<!-- platforms -->
| Component | Original macOS ARM64 | Linux x86-64 |
| --- | ---: | ---: |
| L898 · Timing at 1% loss, 102,400 total | 1,732 (42.29%) | 1,698 (41.46%) |
| L901 · Audience at unequal loss, 25,600 total | 4,081 (99.63%) | 4,086 (99.76%) |
<!-- /platforms -->

The 1% loss prediction still failed and the unequal-loss component still passed. Every component status and all 24 claim verdicts agree. We retain a [separate Linux archive](../m6f/linux-x86_64) and require exact native replay for both systems. Both draws use the same registered seeds. They cannot be pooled as independent replications.

## Verdicts and decision

<!-- decisions -->
| Status | Count | Claims |
| --- | ---: | --- |
| proved-in-lean | 1 | L892 |
| reproduced | 15 | L878, L879, L881, L882, L883, L885, L886, L887, L889, L891, L893, L894, L895, L897, L899 |
| refuted | 6 | L884, L888, L890, L898, L900, L901 |
| stated | 2 | L880, L896 |
<!-- /decisions -->

The three stages contain 84 independent series of 4,096 trials, or 344,064 synthetic experiments. We replayed the archive and independently reconstructed the same 84 streams, 816 event counts and 384 estimate summaries. The rational checks included all 21 earlier loss intervals and 28 positive cases at and around the first zero. The exact L892 proof is separate from these checks.

The sampling diagnostics use approximate unpooled normal intervals and first-order variance propagation. Missing outcomes expand each arm over every completion. The simulation decisions separately allow four percentage points per rate and eight per difference across the registered family. Any failed component refutes a conjunction. “Stated” means the simulation bound was inconclusive. A frequency of 100% describes these trials only.

**Stop the synthetic booking series here.** For [#67](https://github.com/weklund/mimetic-lab/issues/67), the audience contrast remains the more promising candidate under the chosen assumptions. It would need independent justification for narrower loss and delivery assumptions before reconsideration. The lab still has to choose between that behavioral question and [P1 on victim identity](minimal-model-v0.md#8-differential-predictions). No claim about borrowed desire, hostility or Girard's account follows from an effect on private naming.

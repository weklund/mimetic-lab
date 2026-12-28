# M6e · Before the First Answer

[Milestone 46](https://github.com/weklund/mimetic-lab/milestone/46) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Preregistered design](m6e-design.md) · [Decisions](../m6e/verdicts.csv) · [Replay](../m6e/README.md)

**What would we learn by asking someone to take a position?** In [M6d](m6d.md) everyone gave an initial answer. That act may help create the persistence we want to explain. In this synthetic study, asking for a judgment can make an earlier nomination more influential even when the observer simply pays closer attention. Separating who sees each decision resolves some of the ambiguity. A second, independent task helps only to the extent that its results carry over to the booking case.

The most informative failure came from the forecasts. At 3,200 observations per arm, two rules predicted all seven population effects on sanctions within two percentage points in 99.78% and 100% of their respective trials. They were uniquely identifiable among the candidates in **59.91% and 26.68%**. At 12,800 per arm, a shared measurement error made the analysis consistently choose the wrong rule for own classification.

All probabilities were assigned. No participants, recordings of people, actual sanctions or empirical verdicts. The results below use the published design, with [one correction to the implementation after evaluation](#what-changed-after-evaluation).

## 1. Does giving an answer make a nomination stick?

A booking disappears. An earlier reader nominates one of two coordinators. Each observer either sees that nomination or receives a hidden marker. In separate private tasks they read, transcribe the earlier selection or give their own judgment. A fourth task rehearses a random label without a nomination. After a delay, a record is neutral or strongly favors the nominee's innocence. All observers can name either coordinator or withhold judgment.

For each task, measure the change in final naming when the nomination is shown. Use everyone assigned, including those who withhold. Write **N** for this change under neutral evidence and **S** for the change after the challenge. The neutral arm measures how much influence survives an ordinary delay without requiring readers to give an earlier answer.

Consider the exposure-only rule. The neutral shifts are 6, 8 and 10 points for reading, transcription and judgment. Under challenge these become 4.8, 6.4 and 8 points. **Each task retains 80%**. A raw comparison still gives judgment a 1.6-point advantage over transcription. At 6,400 per arm the raw test detects that difference in 54.22% of trials.

The adjusted contrast is `S_judge × N_transcribe − S_transcribe × N_judge`. It is zero in this example. With adequate positive neutral effects, its sign compares the shares retained without dividing by an unstable estimate. We require both estimated neutral effects above two points and both 95% normal half-widths at most four points, with positive variances. The adjusted test calls a positive effect in 2.51% of exposure-only trials.

The table shows rates across **all** trials at 6,400 per arm (102,400 synthetic observers each). Low leverage means the precision or strength check failed. Other columns show positive tests. The last two use neutral evidence.

<!-- first -->
| Initial response rule | Low leverage | Raw gap | Adjusted, gated | Transcribe vs read | Highlight |
| --- | ---: | ---: | ---: | ---: | ---: |
| Label rehearsal | 0.00% | 9.13% | 2.22% | 37.92% | 100.00% |
| Exposure only | 0.00% | 54.22% | 2.51% | 36.38% | 2.17% |
| Own answer | 0.00% | 100.00% | 99.93% | 38.53% | 2.47% |
| Partial silent judgment | 0.00% | 99.95% | 64.28% | 38.67% | 2.12% |
| Full silent judgment | 0.00% | 55.22% | 2.17% | 38.55% | 2.49% |
| Weak transcription | 88.18% | 100.00% | 7.01% | 0.00% | 2.88% |
| Extra attention | 0.00% | 100.00% | 100.00% | 37.38% | 2.71% |
<!-- /first -->

* **What separates.** Under commitment to one's answer, judgment retains 80% and transcription 20%. The adjusted test detects this in 99.93% at the largest budget. Reading and transcribing differ by two points initially. Their contrast only detects this in 38.53% there. The neutral highlight is a stronger control against the specified label rule.
* **What remains tied.** Extra attention while judging gives the exact same final distributions as commitment in all 16 arms. Silent commitment while reading matches exposure alone. The design can test the effect of requesting an answer. It cannot establish whether a person privately decided earlier. Initial responses are integrated out, so the contrast says nothing about which individuals switched.
* **What missed.** At 400 per arm, every commitment trial lacked leverage. At 1,600, 73.44% detected the adjusted effect, too close to the 70% threshold to settle L857. When transcription already retains half the effect, even 6,400 yields only 64.28% against an 80% target (L858). With weak transcription 88.18% lack leverage, leaving L860 unresolved despite perfect highlight detection in the label rule.
* **Missing judgments.** Under commitment the population contrast is 0.0048 in probability-squared units. With 1% independent loss and arbitrary completion its lower bound stays positive at 0.00197208. With 3% it falls to −0.00351528 and zero is possible. The four effects use disjoint arms, so all corners can be attained. This is a population calculation.

[Final distributions](../m6e/cells.csv) · [Contrasts](../m6e/recording.csv) · [Loss bounds](../m6e/loss.csv) · [All budgets](../m6e/first-power.csv)

## 2. Who has to see which decision?

Fresh observers give a judgment and can then spend one artificial token to suspend a coordinator. The first reader can see the judgment, a different evaluator can see the action, both can see their respective decisions or neither can. A fifth panel gives the evaluator access to the first public record too. There is no feedback. The later audience is revealed only after the judgment. A benign comparison replaces suspension with a costly folder rescan.

Comparing complete privacy with both decisions visible and linked leaves **five explanations exactly tied** in the booking case. Each raises the disclosure effect from two to six points. Separating the audiences distinguishes an earlier public commitment, current scrutiny, simultaneous visibility and access to the linked record. The benign task distinguishes general sensitivity to a linked record from linkage specific to blame.

These are positive test rates at 1,600 per arm (32,000 observers). Earlier and current are average effects of the respective audiences, joint is their interaction, and link compares linked with separate records when both decisions are visible. The fifth column requires both a positive booking link and a positive booking-minus-benign link difference.

<!-- audience -->
| Audience rule | Earlier | Current | Joint | Link | Link and difference | Endpoints |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Constant | 2.54% | 2.49% | 1.95% | 2.08% | 0.56% | 2.37% |
| Earlier | 94.09% | 2.95% | 2.39% | 2.61% | 0.81% | 71.04% |
| Current | 2.39% | 93.70% | 2.47% | 2.08% | 0.66% | 69.19% |
| Linkage | 2.76% | 2.76% | 2.49% | 68.29% | 2.59% | 70.14% |
| Blame linkage | 2.98% | 2.17% | 2.76% | 69.02% | 39.26% | 68.55% |
| Both audiences | 43.85% | 44.12% | 44.07% | 2.71% | 0.95% | 68.38% |
| Effort | 2.27% | 94.07% | 2.29% | 2.54% | 0.93% | 69.02% |
<!-- /audience -->

The earlier and current effects clear their targets, but the 68.29% detection rate for linkage leaves L864 unresolved. At 6,400 the blame-specific rule clears both linkage tests in 94.75% of trials. Requiring both audiences without record access gives 99.95% endpoint detection and just 2.17% linkage calls. Visibility-induced effort still matches present evaluation in every distribution. A difference in visibility can identify when an effect arises while leaving its reason open.

[Exact effects](../m6e/audience.csv) · [All budgets and contexts](../m6e/audience-power.csv)

## 3. Can other behavior predict an unseen sanction?

Eight benign probe groups each supply two answers from the same synthetic observer. Does this person respond to a particular cue? Will they pay for a check on another record? Each group has the same marginal rates, 30% and 40%. Without pairing, the overlap can be anywhere from 0% to 30%. Multiplying gives 12% under independence. The overlap is actually set to 16% for defending one's classification and 6% for extra attention.

Each rule uses this overlap as its forecast of the extra probability of a paid target sanction in specified conditions. It predicts zero elsewhere. The seven pairs of booking arms vary the task, disclosure, reliability, label stability, audience and whether the loss has been repaired. The two hardest rules both activate in cells 3, 4 and 6. Only the magnitude separates them. All eight controls are observed in every generating world. The analyst knows the candidate schedules. **Transfer of the joint frequency is an assumption**, with no fitted parameter in the booking domain.

Accuracy uses the generating rule's predicted effects against synthetic population truth. It requires every cell within two points. Unique recovery asks whether only the correct candidate fits the observed data given simultaneous sampling uncertainty. Each candidate must use one value across all active cells. It must allow zero on each inactive cell. Empty or multiple sets withhold a unique call.

<!-- accuracy -->
| Generating rule | Accurate at 3,200 | Unique at 800 | Unique at 3,200 | Unique at 12,800 |
| --- | ---: | ---: | ---: | ---: |
| Label (F) | 99.68% | 85.16% | 100.00% | 100.00% |
| Learning (L) | 99.98% | 0.20% | 100.00% | 100.00% |
| Own classification (I) | 99.78% | 0.00% | 59.91% | 100.00% |
| Attention (J) | 100.00% | 0.00% | 26.68% | 100.00% |
| Visibility (V) | 99.98% | 0.02% | 100.00% | 100.00% |
| Linked record (K) | 99.63% | 0.00% | 98.83% | 100.00% |
| Repair (R) | 99.93% | 0.00% | 100.00% | 100.00% |
| Person tracking (M) | 99.73% | 95.63% | 100.00% | 100.00% |
<!-- /accuracy -->

At 3,200, the average maximum absolute discrepancy against **observed** effects is 1.53 points for own classification and 1.35 for attention, versus 4.74 and 6.65 using products of marginals. Accurate magnitude predictions still leave rival rules plausible (L871). At 12,800, paired controls separate all eight listed rules in every trial. That comparison consumes **281,600** synthetic observations per trial for one calibration regime and one world, spread across eight probes and fourteen action arms. These budgets illustrate an identification problem. They do not establish feasible human sample sizes.

### How often did the forecasts match the observed samples?

**Exploratory analysis added after review.** We kept the same paired forecasts, clean controls and complete booking outcomes. A population hit places every forecast within two percentage points of the known effect. For an observed hit, we apply that same inclusive threshold to the seven measured differences between shown and hidden groups. Sampling variation in the booking arms can move those differences away from the underlying effects.

The first three rates use all 4,096 trials at 3,200 per arm. We score the generating rule in every trial. The last column looks only at trials where its forecast met the two-point cutoff. Among those hits, how often did the registered uncertainty intervals still admit several rules? A rival can remain compatible even if its own point forecast misses the cutoff.

<!-- observed -->
| Generating rule | Population hit | Observed hit | Correct alone | Multiple fits among observed hits |
| --- | ---: | ---: | ---: | ---: |
| Own classification (I) | 99.78% | 82.28% | 59.91% | 1,445 of 3,370 (42.88%) |
| Attention (J) | 100.00% | 91.60% | 26.68% | 2,798 of 3,752 (74.57%) |
<!-- /observed -->

Attention forecasts matched the observed samples more often, yet attention was harder to distinguish from its rivals. At 800 per arm, **every observed hit** for learning, own classification, attention, visibility, linkage and repair still left multiple rules compatible under the registered intervals. The [results for all eight rules at three budgets](../m6e/observed-accuracy.csv) use the original trials. This analysis changes none of the registered decisions.

### When the controls mislead

![At 12,800 per arm, paired controls always recover own classification, marginals leave ties, and shared error always selects a wrong rule.](../m6e/transfer.svg)

The same own-classification booking outcomes at 12,800 per arm are scored below with alternative control observations or assumptions. Drift permits the effect in each cell to depart from the forecast by the indicated amount. Missing responses receive the full range of possible completions.

<!-- transfer -->
| Calibration and evaluation | Correct alone | Wrong alone | Multiple | Empty |
| --- | ---: | ---: | ---: | ---: |
| Paired responses | 100.00% | 0.00% | 0.00% | 0.00% |
| Marginals alone | 0.00% | 0.00% | 100.00% | 0.00% |
| 2 points of drift | 100.00% | 0.00% | 0.00% | 0.00% |
| 5 points of drift | 61.13% | 0.00% | 38.87% | 0.00% |
| 3% missing actions | 100.00% | 0.00% | 0.00% | 0.00% |
| Shared error | 0.00% | 100.00% | 0.00% | 0.00% |
<!-- /transfer -->

With exact clean probabilities the first alternative to own classification enters at ten points of drift. Sampling uncertainty brings that threshold down in some trials. Five points of drift cost 38.87 points of recovery, too close to the predicted 40 to resolve that part of L876. Losing the final 3% of actions per arm cost **zero** here, refuting the combined prediction. Unlike Q1, this comparison has a ten-point separation between two levels and a different estimator.

In the shared-error condition, 10% of control records turn both answers into yes. The affected overlap becomes **24.4%** for own classification and **15.4%** for attention. The clean sanction effect remains **16%**. Every trial now singles out attention. The intervals protect against sampling variation around a biased measurement. They offer no correction for the bias. This is a finite-budget result. Even 15.4% differs from 16% at population precision.

### When the generating rule is missing

At 12,800 per arm, two omitted rules yield a wrong unique call in **4,096 of 4,096 trials each**. Silent commitment to any real nomination matches person tracking. A ten-point decline in the effect of defending one's classification in the booking domain matches attention. All recorded probabilities agree exactly in each pair, including calibration. An equal mixture of classification and current visibility, and learning restricted to unresolved losses, instead yield empty sets in every trial. Those two need at least eight and twelve points of drift to fit any candidate at population precision.

The omitted examples explain why a good forecast cannot settle motive. A new observation needs to make a risky prediction about where the rival rules diverge. Merely adding another response with an adjustable probability repeats [M6d's problem](m6d.md).

[Profiles and rival entry thresholds](../m6e/population.csv) · [Forecast errors](../m6e/errors.csv) · [All candidate sets and inclusion rates](../m6e/compatibility.csv)

## What changed after evaluation

The [registration](https://github.com/weklund/mimetic-lab/commit/ff29aab3a2d826eb5f3d99f64cbfd257efab32bc) excludes repair R in cell 6 because the loss is repaired. The [implementation](https://github.com/weklund/mimetic-lab/commit/f8423925ff298fe15b504534105334c5038bde81) accidentally included R in that forecast. The [published control-only predictions](https://github.com/weklund/mimetic-lab/commit/52156a64b5470e93bd9bbf9249f6820b278e810d) therefore disagreed with the design in one of 56 rule-by-cell entries at all budgets and in both regimes. The evaluation generator already followed the design.

We retained the [entire initial run](https://github.com/weklund/mimetic-lab/commit/d601b699c19613ffef9f874390a5a177b4c3a02a), [first forecasts](../m6e/as-run-forecasts.csv) and [first decisions](../m6e/as-run-verdicts.csv). The [correction](https://github.com/weklund/mimetic-lab/commit/0365229304dec2615536ac4017db10a98593005d) removed that single activation and rescored the identical observations after seeing results. The new test checks every activation against the design and each listed generator. The raw control file, all seeds, first two analyses, arm totals and 36 held-out count digests agree with the original. No threshold, prediction statement or observation changed. **The corrected forecast for R in cell 6 was not published blind.** It implements the rule published before sampling.

| Decision component | First run | Corrected | Consequence |
| --- | ---: | ---: | --- |
| L867, all population comparisons | Failed | Passed | Refuted → reproduced |
| L869, repair accuracy at 3,200 | 0/4,096 | 4,093/4,096 | Refuted → reproduced |
| L871, attention alone at 3,200 | 1,085/4,096 | 1,093/4,096 | Still refuted |
| L873, repair alone at 12,800 | 0/4,096 | 4,096/4,096 | Refuted → reproduced |

## Decisions and scope

<!-- decisions -->
| Verdict | Count | Claims |
| --- | ---: | --- |
| Reproduced | 18 | L854, L855, L856, L859, L861, L862, L863, L865, L866, L867, L868, L869, L870, L872, L873, L874, L875, L877 |
| Refuted | 3 | L858, L871, L876 |
| Stated | 3 | L857, L860, L864 |
<!-- /decisions -->

The first run had 15 reproduced, six refuted and three stated. The table uses the corrected implementation. Six comparisons are exact. The other 18 predictions use 4,096 trials per series. We allow 4.2 percentage points per rate and 8.4 per rate difference for simulation uncertainty across the registered family. A single failed component refutes a conjunction. Stated means the bounds did not resolve the claim. The separate within-trial intervals for Q3 protect the 38 measured proportions in a regime. Neither allowance covers misspecification. A rate of 100% describes these trials.

Across 78 evaluation series there were 319,488 synthetic experiments. Six calibration series supplied 24,576 trials reused across worlds. Reanalyses share the same observations. The [independent implementation](../m6e/audit.py) reconstructed all 84 streams and checked all 5,133 event counts under the same laws and seeds.

**Decision for [#67](https://github.com/weklund/mimetic-lab/issues/67).** The narrow question worth keeping is whether asking for an answer changes later choices, with a read-only baseline and a transcription control. To claim more, we would need independent evidence on attention, errors shared by the two probes and how much behavior changes across tasks. This booking case contains no demonstrated borrowing of desire. The proposed transition from desire to rivalry belongs with [C1](c1.md). [L774](../../claims/claims.yaml) stays stated. The one empirical M6 test remains unused.

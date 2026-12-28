# M6a · Does an Audience Change Whom We Blame?

[Milestone 42](https://github.com/weklund/mimetic-lab/milestone/42) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Design](m6a-design.md) · [Ballot screens](../m6a/screens.md) · [Replay](../m6a/README.md) · [Claims](../../claims/claims.yaml)

**Design recommendation.** Resolve how to handle skipped answers before choosing a sample size. With complete synthetic ballots, 3,904 observers detected a ten-point interaction in 84.42% of experiments even when its size varied across blocks. With 5% independent skips at 3,200 observers, the conservative method detected it in just 1.92%. In this example even an infinite sample would leave the worst-case population bounds straddling zero.

**No people took part.** The assumed effects are deliberately invented. L774 asks a question about people and remains untested. Of 14 registered synthetic checks, 12 reproduced and two were refuted. No G claim changes. The lab still has its single M6 test available.

## What would we learn from the experiment?

Two coordinators had access to the same workshop calendar. Someone removed a booking. The available log cannot distinguish them. One earlier reader named A or B. Does disclosing that nomination have a larger effect when that reader will see the observer’s answer?

Randomize **both** disclosure and audience. Even in the hidden groups, keep the earlier reader's identity and choice on the assignment record. Otherwise there is no baseline for how often an observer would independently pick the same person. Keep that target off the hidden screen. Every observer makes one judgment. Balance A and B nominations and option order within blocks. A visible answer would be shown only to the earlier reader, under a temporary label, after all voting closes.

| Observer's answer | Nomination hidden | Nomination shown | Disclosure effect |
| --- | --- | --- | --- |
| Confidential | PH | PS | PS − PH |
| Seen by the earlier reader | VH | VS | VS − VH |

Each cell is the fraction naming the assigned target. The primary contrast is **D = (VS − VH) − (PS − PH)**. An explicit “insufficient evidence” counts as a response. A skip or withdrawal leaves the judgment unknown. A display failure stays in the assigned cell. The [script and rival predictions](m6a-design.md#what-would-discriminate) make this a test of audience sensitivity in expressed judgments. The [C2 result](c2.md) motivates the confidential comparison. [I7](i7.md) cautions against reading two forms of reporting as independent measurements of the same belief.

### One number can hide three stories

The exact fixtures give the following changes in percentage points when the nomination is shown. A change in the share naming someone need not reflect anyone switching their answer. Different observers see each condition.

| Fixture | Confidential target | Visible target | Visible other | Visible abstention | D |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same gain either way | +10 | +10 | −10 | 0 | 0 |
| More visible naming at the expense of the alternative | 0 | +10 | −10 | 0 | +10 |
| Less confidential naming | −10 | 0 | 0 | 0 | +10 |
| Fewer visible abstentions | 0 | +10 | 0 | −10 | +10 |

The last three generate the same interaction. Report each component and the full response composition before interpreting a positive result. The design cannot by itself distinguish wanting to agree, interpreting the file differently, paying closer attention or anticipating judgment. A confidential report can still reflect social influence. We do not observe an individual's change of mind.

## What does the sample buy?

![Power by assigned sample size for constant and varying effects, alongside the joint diagnostic](../m6a/power.svg)

All rows below assume a ten-point interaction, zero private effect, complete ballots and 16 observers per earlier reader. Each independent block has two distinct readers, one nominating each coordinator. The constant case uses independent choices. The varying case adds common block and reader shifts, an A/B difference and a ±15-point shock to the visible-shown cell. Those shocks are stress assumptions. They are not estimates from a participant pool.

<!-- samples -->
| Observers | Blocks | First readers | Constant | Varying | Private equivalent¹ | Both¹ | Both² |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 800 | 25 | 50 | 29.43% | 25.65% | 0.01% | 0.00% | 0.01% |
| 1,600 | 50 | 100 | 52.40% | 47.21% | 0.79% | 0.48% | 0.46% |
| 3,200 | 100 | 200 | 82.72% | 76.63% | 33.93% | 30.40% | 28.58% |
| 3,904 | 122 | 244 | 89.84% | 84.42% | 48.65% | 46.22% | 43.81% |
| 4,800 | 150 | 300 | 94.79% | 91.23% | 64.01% | 62.65% | 61.16% |
| 6,880 | 215 | 430 | 98.90% | 97.67% | 84.20% | 83.87% | 83.98% |
| 12,800 | 400 | 800 | 100.00% | 99.98% | 98.90% | 98.90% | 98.94% |
<!-- /samples -->

¹ Constant effect. ² Varying effect. “Both” means positive direction and a 90% confidential-effect interval wholly inside ±5 points. This joint diagnostic is for planning only. **Failing to detect a confidential effect does not establish equivalence.** The exact same ten-point design at 3,200 observers detected the interaction 82.72% of the time but met both criteria only 30.40% of the time under independent choices.

* **For direction alone**, 3,904 is the first tested size above 80% under varying effects at this reuse level. It requires 244 eligible earlier readers, 122 for each target, in addition to the observers. At 4,800 the registered check reached 91.23%. Neither figure includes people screened out or source abstentions.
* **For a stronger interpretation**, the joint probability reached 83.87% at 6,880 independent observers. The illustration with a private effect of −2 points and a visible effect of +10 at 3,904 reached 97.07% for direction but only 33.03% for both. A larger gap can make the private equivalence requirement harder if it comes from a private decrease.
* **For a five-point interaction**, independent-choice power was 31.08% at 3,200, 56.85% at 6,880 and 83.47% at 12,800. Decide what would matter before committing to a panel size.
* **For source recruitment**, holding 3,200 observers fixed in the varying case, increasing reuse from 8 to 16 to 32 per source reduced the number of independent blocks from 200 to 100 to 50. Power fell from 81.07% to 76.63% to 69.19%. This changes the number of block shocks as well as the number of readers. It does not isolate a source-only effect.

The [independent benchmark](../m6a/planning.csv) uses the upper bound ¼ on Bernoulli variance. With four equally sized cells the interaction variance is at most 4/N and either disclosure contrast has variance at most 2/N. The approximate two-sided 5% test at 80% power requires 1,396, 3,140 and 12,560 observers for 15, 10 and 5 points. The equivalence calculation alone gives 6,852 when the true private shift is zero. Allow for complete blocks when translating these approximations to the proposed design.

## Why absent answers dominate the decision

At 3,200 observers, the available-case comparison found a positive effect in **16,383 of 16,384** experiments with selective skipping and zero true effect. Conservative bounds found one in 394. In the other direction, with independent 5% skips and a true ten-point effect, available cases yielded 82.24% positive and the bounds only 1.92%. The [worked example](../m6a/example.json) shows a single synthetic dataset where these calls diverge.

**Post-run explanation of L788.** Suppose a fraction r goes missing independently in every arm. The observed target share on the randomized denominator then approaches (1 − r) times the true share. Two cells enter D negatively and two positively. Filling the missing values against or in favor of the effect gives the population range **[(1 − r)D − 2r, (1 − r)D + 2r]**. The following values are percentage points before sampling uncertainty.

<!-- losses -->
| Skips in each cell | Lower bound | Upper bound |
| ---: | ---: | ---: |
| 0% | 10.00 | 10.00 |
| 1% | 7.90 | 11.90 |
| 2% | 5.80 | 13.80 |
| 3% | 3.70 | 15.70 |
| 4% | 1.60 | 17.60 |
| 5% | -0.50 | 19.50 |
<!-- /losses -->

For D = 0.10, the lower limit reaches zero at r = D/(2 + D) = **1/21**, about 4.76%. This is a population boundary for this particular analysis and equal independent loss. Finite samples need more margin. The registered replay averaged −0.47 to 19.52 points at 5% loss. A [second calculation](../m6a/sensitivity.py) without the generator or inference helpers reconstructed exactly 314 positive calls from the same random stream. This checks the arithmetic on existing draws. It adds no new trials or claim decisions.

Under selective skipping the two positive-weight cells instead retain a target share of 0.35/0.87 among responders, while the negative-weight cells retain 0.28/0.93. The available-case interaction therefore tends to about +20.24 points even with a true zero. Enlarging the sample reinforces the error.

## Calibration and failure cases

Reference size of 3,200 observers, 100 independent blocks. D input is in percentage points. The positive and negative columns require the entire two-sided 95% interval on the corresponding side of zero. Coverage checks the generating assignment contrast. Private equivalence refers to the interval falling within the band, including in cases where the true private effect is outside it. The naive column ignores both grouping and missing responses.

<!-- baseline -->
| Artificial case | D input | Positive | Negative | Reject zero | Coverage | Private equivalent | Both | Naive positive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| flat | 0 | 2.32% | 2.67% | 4.99% | 95.01% | 33.44% | 0.16% | 2.46% |
| common | 0 | 2.59% | 2.55% | 5.14% | 94.86% | 0.01% | 0.01% | 2.60% |
| audience | 10 | 82.72% | 0.00% | 82.72% | 94.95% | 33.93% | 30.40% | 83.56% |
| weak | 5 | 31.08% | 0.02% | 31.10% | 94.97% | 33.92% | 8.96% | 31.26% |
| strong | 15 | 99.08% | 0.00% | 99.08% | 94.78% | 34.09% | 34.06% | 99.16% |
| private_drop | 10 | 84.94% | 0.00% | 84.94% | 95.15% | 0.01% | 0.00% | 85.72% |
| less_abstention | 10 | 82.61% | 0.00% | 82.61% | 94.89% | 33.71% | 30.47% | 83.23% |
| high_abstention | 10 | 96.14% | 0.00% | 96.14% | 95.23% | 75.02% | 73.62% | 96.42% |
| illustration | 12 | 94.02% | 0.00% | 94.02% | 95.15% | 25.34% | 23.24% | 94.44% |
| block_null | 0 | 2.56% | 2.26% | 4.82% | 95.18% | 0.01% | 0.01% | 3.47% |
| block_gap | 10 | 76.63% | 0.00% | 76.63% | 95.14% | 34.75% | 28.58% | 81.60% |
| loss | 10 | 1.92% | 0.00% | 1.92% | 100.00% | 0.00% | 0.00% | 82.24% |
| selective | 0 | 2.40% | 0.00% | 2.40% | 97.60% | 0.00% | 0.00% | 99.99% |
| outage | 8 | 64.07% | 0.00% | 64.07% | 95.02% | 34.05% | 23.80% | 64.90% |
<!-- /baseline -->

The largest null rejection rate was 5.14%. Complete-case scenarios had at least 94.78% coverage. In the outage scenario one fifth of shown nominations failed at random. The assignment effect fell from ten to eight points and power fell to 64.07%. A distinct outage message could itself matter in real use. Giving that message the hidden probability is a modeling choice.

The analysis takes a Student interval over independent block contrasts. For absent answers it takes the lower endpoint for the minimizing completion and upper endpoint for the maximizing one. Hence 100% simulated coverage under independent loss can accompany very little information about direction. The [design](m6a-design.md#locked-synthetic-analysis) specifies the approximation and its zero-variance fallback. No guarantee extends to dependent blocks, new panel populations, unequal quotas, different cases or interactive audiences.

## Registered decisions

[Design commit](https://github.com/weklund/mimetic-lab/commit/ead892269a73827f6f057d305210b59379460841) → [frozen implementation](https://github.com/weklund/mimetic-lab/commit/999c9bc963169e00a1e1e0a0212d8fbc69acb5d5) → [synthetic archive](https://github.com/weklund/mimetic-lab/commit/f5934456b849f0e993fa62607c48860e18ef5895). There were 31 designs × 16,384 experiments = 507,904 experiments. The [power table](../m6a/power.csv) gives bias or mean bounds, both directions and Monte Carlo standard errors for each event. Maximum binomial simulation standard error is 0.391 percentage points. The [simultaneous allowance](m6a-design.md#registered-rehearsal) is deliberately wider and covers simulation error only. The [verdicts](../m6a/verdicts.csv) use unrounded counts and require both parts of L787.

<!-- scores -->
| Claim | Check | Result | Rule | Allowance | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| L775 | Assignment and disclosure | Pass | All | Exact | reproduced |
| L776 | Ballot recovery | Pass | All | Exact | reproduced |
| L777 | Missing completions | Pass | All | Exact | reproduced |
| L778 | Planning and quantiles | Pass | All | Exact | reproduced |
| L779 | max null rejection | 5.14% | <= 8% | ±2 pp | reproduced |
| L780 | min complete coverage | 94.78% | >= 92% | ±2 pp | reproduced |
| L781 | audience 3200 | 82.72% | >= 80% | ±2 pp | reproduced |
| L782 | block_gap 3200 | 76.63% | >= 80% | ±2 pp | refuted |
| L783 | block_gap 4800 | 91.23% | >= 80% | ±2 pp | reproduced |
| L784 | block_gap K8 minus K32 | 11.88% | >= 5% | ±4 pp | reproduced |
| L785 | audience equivalence | 33.93% | <= 50% | ±2 pp | reproduced |
| L786 | audience joint | 83.87% | >= 80% | ±2 pp | reproduced |
| L787 | selective naive | 99.99% | >= 20% | ±2 pp | reproduced |
| L787 | selective bounded | 2.40% | <= 8% | ±2 pp | reproduced |
| L788 | loss bounded | 1.92% | >= 50% | ±2 pp | refuted |
<!-- /scores -->

## Proposed next decision · M6b

Review whether this is the question worth spending M6 on. [P1](minimal-model-v0.md#8-differential-predictions) asks which victim characteristics matter. This design holds the case fixed and addresses the response to a named suspect. It cannot answer P1. If the lab chooses the audience question, agree on one meaningful contrast and decide whether the private equivalence diagnostic is necessary for the intended interpretation.

Before recruitment, review ethics, voluntary skipping and withdrawal, genuine source supply, panel independence, audience delivery and consent. Keep an explicit way to decline to name anyone. Verify that logging and display failures can be distinguished from deliberate nonresponse. Evaluate a range of plausible missingness patterns and document any extra assumptions needed to narrow the bounds. Then choose the sample and freeze the human protocol or stop for infeasibility. [Issue #67](https://github.com/weklund/mimetic-lab/issues/67) remains open.

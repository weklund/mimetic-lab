# M6d · The Burden of Commitment

[Milestone 45](https://github.com/weklund/mimetic-lab/milestone/45) · [Preregistration](m6d-design.md) · [Decisions](../m6d/verdicts.csv) · [Replay](../m6d/README.md) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67)

**An earlier nomination can have a larger effect in public simply because it influenced more observers at the outset.** In one synthetic comparison, the public and private groups each retained 48% of the original shift after contrary evidence. A test looking only at the later judgments found a public advantage in 92.60% of trials. Accounting for the initial shift reduced the positive rate to 2.43%.

Releasing an observer from a prior commitment separated two rules that [M6c](m6c.md) could not distinguish. Opening the action menu also separated them, but the ranking reversed when we exchanged one assumption about behavior after retraction. Different motives still produced exactly the same histories.

These results concern invented response laws. We collected no human data, imposed no real sanctions and drew no conclusion about Girard's account of collective hostility. The empirical candidate L774 remains untested.

## One observer, three choices

Two coordinators could have removed a fictional workshop booking. An earlier reader nominated one of them, T. The other is O. Each observer either sees the earlier nomination or learns that it is hidden. The coordinator used for comparison is fixed in advance in both arms.

1. **First judgment X.** Name either coordinator or say there is insufficient evidence. In public the earlier reader sees this choice. In private nobody else sees it.
2. **Later judgment Y.** After a delay, reconsider privately. A reminder either records the original choice without further comment or explicitly releases the observer from any expectation to uphold it. A separate record either adds no evidence or strongly supports T's innocence.
3. **Action Z.** Only after Y does the observer see the available options. One artificial token suspends a coordinator's fictional booking privileges. Declining costs nothing. The limited menu permits a sanction only against the person just named. The open menu allows either person even after a judgment of insufficient evidence.

An **effect** is the rate when the earlier nomination is shown minus the rate when hidden. We keep every assigned observer in the denominator. Each observer sees one condition, so comparisons across conditions use different observers. We can link an observer's three responses within a condition.

The exact study enumerates 27 histories in each of 768 cells. Each of eight rules has 96 combinations of initial influence, visibility, reminder, evidence, menu and disclosure. Some public controls intentionally repeat as private influence varies. With the M6c restrictions restored, every probability in the 20 comparable earlier distributions agrees exactly. [History probabilities](../m6d/histories.csv) · [Arm levels and differences](../m6d/effects.csv)

## 1 · Does release from commitment change the response?

**Yes for duty that depends on public accountability.** After a strong challenge the effect on naming T fell from 4.80 to 1.20 percentage points when the observer was released. The effect on paying to sanction T fell from 2.40 to 0.18 points. Both stayed constant under persistent hostility.

The table shows the reduction in each disclosure effect when a public first judgment is followed by release. Positive numbers mean a smaller effect under release. The action menu is limited. Values are percentage points.

<!-- release -->
| Rule | Reduction in judgment effect | Reduction in action effect |
| --- | ---: | ---: |
| No effect | 0.00 | 0.00 |
| Focal label | 0.00 | 0.00 |
| Learning | 0.00 | 0.00 |
| Contingent duty | +3.60 | +2.22 |
| Persistent hostility | 0.00 | 0.00 |
| Partial obligation | +1.80 | +1.11 |
| Internal duty | 0.00 | 0.00 |
| Contingent hostility | +3.60 | +2.22 |
<!-- /release -->

The difference comes from an assumption we can inspect. Under contingent duty, release removes the extra willingness to defend the earlier choice. Under persistent hostility it changes neither revision nor action. Under partial obligation only half the induced commitment survives release. With neutral evidence, release has zero effect on the second judgment under every rule. It can still change the willingness to act.

At 12,800 synthetic observers, a test detected the duty-related reduction in judgment in **73.60%** of trials and the reduction in paid action in **93.82%**. Both were detected together in 71.00%. L838 required at least 80% for each outcome, so it was refuted. At 3,200 only 16.42% detected both (L837). For partial obligation at 51,200, joint detection reached 67.55%, too close to the 70% threshold for a verdict under the registered allowance (L839).

## 2 · Does a private first judgment produce the same resistance?

**The initial response matters.** Consider persistent hostility. Showing the nomination raises initial T naming by ten points in public and five in private in the weaker private condition. Of the added T namers, 60% retain the influence through the delay, then 80% of those retain T after the challenge. The product is 48% in both settings.

| Under persistent hostility | Public | Private |
| --- | ---: | ---: |
| Initial shift | 10.0 points | 5.0 points |
| Later shift | 4.8 points | 2.4 points |
| Later shift divided by initial shift | 48% | 48% |

The 2.4-point gap in later responses is real within the model. Reading it as evidence that public commitments are harder to revise would be a mistake.

We used two adjustments. The first assumes we know the ratio of initial shifts and scales the public comparison accordingly. The second estimates both initial shifts. It compares the public later shift times the private initial shift with the private later shift times the public initial shift. With positive initial shifts this compares the fractions retained without dividing by noisy estimates. The standard error accounts for both judgments coming from the same observer.

![At half private uptake, adjusting for unequal initial responses reduces the positive rate from 92.60% to 2.43% under persistent hostility. Under contingent duty it remains 86.82%.](../m6d/privacy.svg)

The table gives **percentages of trials** yielding a positive public advantage. Each row uses 8,192 trials with a ten-point public shift, the limited menu, a neutral reminder and strong evidence.

<!-- privacy -->
| Rule | N | Initial private shift | Raw gap | Known adjustment | Estimated adjustment |
| --- | ---: | ---: | ---: | ---: | ---: |
| Contingent duty | 3,200 | 10 points | 24.61% | 24.61% | 13.54% |
| Contingent duty | 12,800 | 10 points | 73.19% | 73.19% | 68.08% |
| Contingent duty | 51,200 | 10 points | 99.96% | 99.96% | 99.95% |
| Contingent duty | 51,200 | 5 points | 100.00% | 93.26% | 86.82% |
| Persistent hostility | 3,200 | 10 points | 2.51% | 2.51% | 1.31% |
| Persistent hostility | 12,800 | 10 points | 2.33% | 2.33% | 2.14% |
| Persistent hostility | 51,200 | 10 points | 2.65% | 2.65% | 2.44% |
| Persistent hostility | 51,200 | 5 points | 92.60% | 2.34% | 2.43% |
| Partial obligation | 3,200 | 10 points | 9.01% | 9.01% | 4.88% |
| Partial obligation | 12,800 | 10 points | 25.16% | 25.16% | 21.11% |
| Partial obligation | 51,200 | 10 points | 72.03% | 72.03% | 66.78% |
| Partial obligation | 51,200 | 5 points | 99.76% | 37.93% | 31.85% |
<!-- /privacy -->

Under contingent duty, public retention is 48% while private retention is 12%. With half the initial private influence, estimating the adjustment still detected the difference in 86.82% of trials at 51,200 observers. Knowing the ratio in advance gave 93.26%. The 6.45-point difference calculated from unrounded counts fell short of the predicted 15 points (L846). With partial obligation, estimating the adjustment detected the smaller contrast in only 31.85%.

**Boundary.** If disclosure has zero initial effect in private, the adjusted population contrast vanishes for all eight rules. No private response was induced whose persistence we could compare. A zero here cannot establish equal retention. The archive reports how often either estimated initial shift was nonpositive, with no trials dropped. This adjustment depends on the stipulated response process. It cannot by itself isolate a causal effect of public commitment.

## 3 · What if the observer can sanction either person?

**The excess of sanctions against T survived the open menu. Its interpretation changed.** With public commitment still in place and strong contrary evidence, contingent duty and persistent hostility both produced a 2.40-point effect on the limited menu. With either coordinator eligible, their effects were 2.16 and 2.64 points. The effect under simple repetition rose from 0.18 to 2.04 points.

All entries below are percentage-point differences. The change column subtracts the limited T effect from the open T effect. The signed measure in the last column counts a sanction against T as +1 and against O as −1 only when the observer named T first and then withheld judgment. All other histories count as zero.

<!-- action -->
| Rule | T limited | T open | Change | O open | Any open | Signed effect after withholding |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No effect | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Focal label | +0.18 | +2.04 | +1.86 | -0.48 | +1.56 | +1.44 |
| Learning | +0.60 | +0.54 | -0.06 | -0.48 | +0.06 | 0.00 |
| Contingent duty | +2.40 | +2.16 | -0.24 | -0.57 | +1.59 | 0.00 |
| Persistent hostility | +2.40 | +2.64 | +0.24 | -0.57 | +2.07 | +0.36 |
| Partial obligation | +2.40 | +2.40 | 0.00 | -0.57 | +1.83 | +0.18 |
<!-- /action -->

The open menu gives an ordinary 5% chance to sanction each previously ineligible coordinator. It also lets observers act on an earlier name after retracting it. These options draw from the chance of taking no action. We assume no displacement of an already eligible sanction.

**The ranking depends on one extra probability.** For the two primary rules, 1.2% of the shown group are additional T namers who retain the initial influence through the delay and then retract T. Giving those observers a 40-point extra chance to act on T adds 0.48 points to the overall effect. Assigning that chance to duty instead of hostility reverses the ranking. Across nine pairs of assumptions, duty led in three, hostility led in three and the complete public hold histories matched in the other three. [All nine comparisons](../m6d/swaps.csv)

**Acting after withholding judgment is especially easy to misread.** Both repetition and persistent hostility have the same 40-point extra action probability after retraction. But repetition produces four times as many retractions among the induced, unrefreshed observers. Multiplying the six-point remaining shift by the retraction rate, the ¾ chance of withholding judgment and the 40-point action increment gives 1.44 points under repetition and 0.36 under hostility. At 51,200, the signed test detected the effect in 99.74% of repetition trials and 26.93% of hostility trials. A stronger signal here can result from greater willingness to reconsider.

## What the design still cannot tell us

Two deliberate counterexamples survive every intervention.

* An internal duty to defend one's own decision can persist in private and after release. Independent overrides of ordinary revision and reluctance to pay reproduce the persistent hostility rates. A fair chance of recalling the original choice with an 80-point increment when recalled averages to the same 40-point open action increment.
* Hostility sustained only by public accountability can fade under privacy or release. It matches contingent duty throughout.

In each case the override probabilities from M6c give ¾ + ¼ × ⅕ = ⅘ retention and 7/17 + (10/17 × 3/20) = ½ willingness to act when reinforced. Each pair agrees on every observable history in every cell. These constructions test what follows from the observations alone. They establish neither the prevalence of a motive nor its plausibility in a particular community.

A future study could ask whether a release changes paid choices, measure initial uptake separately and keep the option to decline. Inferring hostility would require independent evidence about how an observer interprets release and why a retracted name still influences action.

## Registered decisions and verification

<!-- decisions -->
| Verdict | Count | Claims |
| --- | ---: | --- |
| Reproduced | 13 | L834, L835, L836, L840, L841, L843, L844, L845, L847, L848, L849, L852, L853 |
| Refuted | 5 | L837, L838, L846, L850, L851 |
| Stated | 2 | L839, L842 |
<!-- /decisions -->

The five refutations concerned joint release detection at 3,200 (L837), the two release thresholds at 12,800 (L838), the benefit of knowing initial uptake (L846), joint action detection across menus at 12,800 (L850) and the signed action test under hostility (L851). For L850, 83.26% under hostility cleared the joint threshold while 67.82% under duty missed it. L839 and L842 remain unresolved. The latter reached 68.08% against a 70% target. [Every decision](../m6d/verdicts.csv)

We drew **196,608 synthetic experiments** across 24 series. N is the total per experiment, split evenly across eight cells. The three comparisons reuse the same public baseline. Positive calls require a contrast above 1.96 estimated standard errors with positive variance. Simultaneous allowances of ±2.8 points on event rates and ±5.6 on differences concern simulation uncertainty. They provide no protection against erroneous assumptions about behavior. [All event rates](../m6d/power.csv) · [Exact contrasts](../m6d/contrasts.csv)

A second implementation reconstructed all 768 distributions, all aggregate history counts and all 288 event counts. Its first pass lost 30 ties on the nonpositive initial shift diagnostic in the smallest null series when it compared sums of floating-point proportions. Comparing integer totals restored agreement. A regression test covers the case. The registered code, archive and decisions were unchanged.

[Preregistration](https://github.com/weklund/mimetic-lab/commit/6030ceb29b290c7db94934759e15b6b1f4952ec3) · [Implementation before samples](https://github.com/weklund/mimetic-lab/commit/044e1d22341c74d47d5e91973a5333d30471cd2f) · [Archive](https://github.com/weklund/mimetic-lab/commit/2d3f99145f3aa550927365a026f5ab3291b834f8) · [Claim map](../../claims/claims.yaml) · [Roadmap](../../ROADMAP.md)

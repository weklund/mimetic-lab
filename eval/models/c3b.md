# C3b · Contagion Without Rivalry

[Registration](c3b-design.md) · [Frozen predictions](https://github.com/weklund/mimetic-lab/commit/7bcc31a67c0e257a238390bebfc78a6ee43afde5) · [Key and scores](https://github.com/weklund/mimetic-lab/commit/e50db3b6b92ad9f7680f68d96de083b898c42b3e) · [Milestone 20](https://github.com/weklund/mimetic-lab/milestone/20) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66)

**One accusation can recruit bystanders who have never competed for an object. Identifying how it spread is harder.** In a group of four, the first bystander named Alex with the same probability under two different contagion rules. By the fourth vote those probabilities were 40.72% and 31.98%. With repeated groups and carefully chosen situations, a blinded observer usually recognized both rules when its assumptions held. It also confidently labeled a third, unavailable rule as one of them in 640 of 768 cases.

Nine of ten registered claims passed. **L117 failed.** The classifier could recognize the leading-side rule almost every time it was true, yet only 54.37% of the times it chose that label was it right in this balanced sample.

## Scope of the comparison

[G4](../../claims/claims.yaml) describes a community in crisis. Here we assign an opening accusation or silence. There is no modeled crisis, no transition from many conflicts to one and no prior crisis required to produce the recorded votes. C3b tests one step in the wider account.

The [Hoover interview](https://www.youtube.com/watch?v=BNkSBy5wWDk) describes a conflict attracting bystanders and gathering speed. Stronger collective recruitment can arise from feedback even if individual responses have diminishing increments. R accumulates every additional vote, U models taking sides and W challenges a reading that requires increasing marginal pressure. Convex and threshold responses remain untested in C3b. [Doran, p. 11, n. 14](https://lonerganresource.com/media/pdf/books/1/53%20-%20The%20Non-Violent%20Cross.pdf#page=11) also attributes the passage about multiplying attraction to *Things Hidden*, p. 26. This is secondary corroboration. The original print locator still needs verification.

## 1. Can hostility spread without rivalry?

Blair accuses Alex. Four bystanders vote in order for Alex, Casey or neither. In these groups everyone sees earlier votes. Nobody wanted a contested object, received a lesson or saw a violation. The opening carries no information about the hidden fact. We calculate every path, retaining abstentions.

- **R, reinforcement** adds the net lead of accusations to a private score. A lead of four adds four.
- **U, leading side** follows the same direction but caps the change at one. This was the rule [C3](c3.md) withheld from its classifier.
- **W, diminishing response** adds the signed square root of the lead. A lead of four adds two. We generated W cases and withheld W from the new classifier.

All three assume that seeing hostility can change a bystander's inclination. The resulting size, growth and unanimity of the reaction are the tests. The lab's rule **M** also lets the history of acquiring a desire affect the response to an obstacle. That connection between G3 and G4 is a separate modeling assumption. **F** gives the same influence to someone who taught an unrelated lesson.

### One named accusation against Alex

Each vote column is the probability of naming Alex on that turn. The private column averages post-exposure inclination across the four voters. Unanimity requires all four to name Alex.

| Rule | Vote 1 | Vote 2 | Vote 3 | Vote 4 | Mean vote | Private | Unanimity |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R | 34.72% | 36.49% | 38.49% | 40.72% | 37.61% | 67.48% | 5.45% |
| U | 34.72% | 33.11% | 32.40% | 31.98% | 33.05% | 62.11% | 1.53% |
| W | 34.72% | 34.49% | 34.65% | 34.94% | 34.70% | 64.37% | 2.60% |
| K, public conformity | 34.72% | 36.49% | 38.49% | 40.72% | 37.61% | 50.00% | 5.45% |

With silence at the start, R and U still respond to later bystanders. Their baseline mean shares are 26.38% and 26.08%, and both private means are 50%. Relative to these baselines, one named accusation raises mean vote share by **11.23 and 6.97 points** and private inclination by **17.48 and 12.11 points** (L109). All four gains pass their respective five and ten point floors.

Under U a larger lead cannot add pressure, but a tie or reversal can remove it. Support declines by 2.74 points from first to fourth while remaining above the silent baseline on average. Under R it grows by 6.00 points. The difference in growth is **8.74 points** and the difference in unanimity is **3.92 points** (L110, floors five and two). Growth alone says little about acceleration.

K makes exactly the same named public choices in distribution as R here while leaving private inclination unchanged. With secret ballots its mean Alex vote falls to 25.74% and R stays at 37.61%. The learning rule I treats the imposed opening and random panel as uninformative. Its mean stays at 25.80% with zero, one or four imposed accusations. The [enumeration](../c3b/direct.json) covers 13 rules, 25 situations and 81 public paths per rule and situation.

## 2. Can the observer recognize contagion when it is on the menu?

The observer chooses among [C3's ten candidates](c3-design.md), R and U. It knows the assigned situations and who sees whom. Each case contains repeated groups with the same hidden rule. Half have two pairs and half a triple plus an isolate. Each voter sees Blair, any outside panel and earlier votes in their own component. The observer sees all ordered votes, with or without two noisy binary reports per voter. One hidden fact is shared across both components of each group.

We compare three ways to spend the same number of groups. **N** varies the opening target, number of endorsements and publicity without prior rivalry. **C** repeats the earlier eight C3 situations with fresh groups. **X** combines N situations with a cross of lesson, teacher, access and number of endorsements. Primary results use X, 96 groups, votes plus reports, the reference parameters and a minimum normalized weight of .80.

| True rule | Correct of 768 | Unresolved | Recall | Adjusted interval | Precision of label |
| --- | ---: | ---: | ---: | --- | ---: |
| R | 710 | 47 | 92.45% | 87.15 to 95.67% | 97.93% |
| U | 765 | 3 | 99.61% | 96.84 to 99.95% | 54.37% |
| M, source memory | 676 | 74 | 88.02% | 81.93 to 92.25% | 97.41% |
| F, familiarity | 706 | 56 | 91.93% | 86.52 to 95.28% | 98.88% |

L112 and L113 clear 60% for all four rules. Each recall denominator includes every unresolved case. Precision divides by every use of that label across all 13 equally prevalent generators. Changing their prevalence changes precision. Across the 12 available rules, 6,689 of 9,216 cases were correct, 57 wrong and 2,470 unresolved.

**N alone cannot separate M, F and R.** Without a lesson or an obstacle all three add the same net lead privately. Their joint probabilities agree across every path and report pattern on both graphs. No N case received any of these labels even with the cutoff removed. Every M versus F comparison tied. The high recovery in X depends on adding situations where the rules can disagree.

### What went wrong with W?

| Groups in X | W called U | W called R | W called MK | W unresolved |
| --- | ---: | ---: | ---: | ---: |
| 24 | 398 | 11 | 56 | 301 |
| 48 | 550 | 12 | 87 | 119 |
| 96 | 640 | 4 | 74 | 50 |

The .80 screen allowed **83.33%** of W cases through as U (adjusted interval 76.64 to 88.40%) and **0.52%** as R (0.09 to 3.37%). L117 required each rate to stay at or below 5%. The U failure appeared on both graphs, 318 of 384 and 322 of 384. Of the 1,407 U labels, 765 were correct, 640 came from W and two from other rules.

The screen measures weight *among the listed alternatives*. It offers no direct test of whether the list fits the observation. More groups increased the frequency of this particular error. With four imposed accusations, the complete-clique mean Alex shares under U, W and R are 34.72%, 45.53% and 70.35%. W has its own dose response even when the classifier calls it U.

## 3. What do more groups and a lower confidence threshold buy?

Reference X with votes and reports. The mean weights the four focal rules equally. The first 24 groups in a case are also present at 48 and 96. All rates include unresolved decisions.

| Groups | M recall | F recall | R recall | U recall | Mean | Mean with votes alone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 21.22% | 46.61% | 48.57% | 64.32% | 45.18% | 15.30% |
| 48 | 56.77% | 74.74% | 75.26% | 90.10% | 74.22% | 46.42% |
| 96 | 88.02% | 91.93% | 92.45% | 99.61% | 93.00% | 77.25% |

Quadrupling the budget gains **47.82 points** (45.22 to 50.42, L114 floor 20). Adding reports at 24 groups gains **29.88 points** (27.35 to 32.41, L118 floor five). Reports are simulated measurements. A sincere private judgment may itself be influenced by other people's accusations.

At 24 groups a lower confidence requirement also changes the interpretation of an M label.

| Minimum weight | M correct | M recall | M precision | F cases called M |
| --- | ---: | ---: | ---: | ---: |
| .80 | 163 | 21.22% | 88.59% | 10 of 768 |
| .65 | 320 | 41.67% | 78.62% | 41 of 768 |
| .50 | 457 | 59.51% | 70.63% | 89 of 768 |
| Unique leader | 506 | 65.89% | 66.75% | 116 of 768 |

Dropping the cutoff gains **44.66 points** of M recall (39.38 to 49.95) and adds **13.80 points** of F cases misclassified as M (10.25 to 17.35). Both meet L115's predicted increases of 20 and five. Ties stay unresolved throughout. Comparing only M and F, the generating rule wins 1,273 of 1,536 comparisons at 24 groups and 1,488 of 1,536 at 96. A restricted comparison removes competing labels and the confidence threshold.

## 4. Which assigned situations distinguish the mechanisms?

With one or four endorsements of Alex, vary who taught the lesson, whether it concerned the desired goal and whether Alex blocked access. Within a lesson and dose, compare the Alex-teacher versus Casey-teacher gap in Alex's vote share under blocked access, then subtract that gap under shared access. Average over the two doses.

| Rule | Goal lesson | Unrelated lesson |
| --- | ---: | ---: |
| M | 35.30 points | 0 |
| F | 35.30 points | 35.30 points |
| R and U | 0 | 0 |

L111 passes the ten-point minimum for M's difference between lessons and F's unrelated effect. All five required zero controls are zero. The two positive results reuse the same response equation where it is active. They are one numerical contrast. The unrelated lesson gives familiarity an opportunity to act where M ignores the teacher.

At 24 groups with reports, the targeted X allocation improves recall over C for all three registered comparisons (L116, minimum ten points each).

| Rule | Earlier allocation C | Targeted X | Change in points | Adjusted interval |
| --- | ---: | ---: | ---: | --- |
| M | 0.91% | 21.22% | +20.31 | 15.78 to 24.84 |
| F | 11.46% | 46.61% | +35.16 | 28.80 to 41.51 |
| R | 5.73% | 48.57% | +42.84 | 37.16 to 48.52 |

C uses the enlarged menu and fresh groups, so its M recovery differs from [the earlier C3 result](c3.md). X changes several assignments at once. This comparison cannot assign the gains to one particular change. It also costs information about other rules. At 96 groups the twelve-rule average fell from 86.92% in C to 72.58% in X. No one has an ally in X. The alliance and baseline rules therefore coincide, and neither receives a label.

## What survives when the observer's assumptions are wrong?

The registered **descriptive stress condition** weakens the actual response gain from 1 to .75 and raises report noise from .10 to .25 together. The observer keeps its reference assumptions. These numbers describe the joint change. They cannot separate its two causes.

| X with 96 groups | M | F | R | U | Mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reference, votes and reports | 88.02% | 91.93% | 92.45% | 99.61% | 93.00% |
| Stress, votes and reports | 1.43% | 6.38% | 2.08% | 78.52% | 22.10% |
| Stress, votes alone | 25.26% | 54.17% | 41.54% | 63.80% | 46.19% |

Under stress with reports, the classifier assigned the mixture MK to 730 of 768 M cases, 656 F cases and 684 R cases. It labeled 760 W cases as U. Extra measurements can hurt when the observer misinterprets them. M, F and R each had high reference recall and each fell below 7% here.

For [#66](https://github.com/weklund/mimetic-lab/issues/66), these results support varying the size of the lead, the lesson and access separately, and checking whether the candidate set omits plausible responses. For [#67](https://github.com/weklund/mimetic-lab/issues/67), the empirical question is whether an imposed accusation shifts private judgment, public alignment or both when participants have no stake in the dispute. The [identification question](https://github.com/weklund/mimetic-lab/issues/68) remains open beyond the specified models. Nothing here establishes what motivates actual bystanders, displacement of blame, collective expulsion or subsequent peace. G1 through G7 remain unchanged.

## Two exploratory analyses after review

The [calculations](../c3b/followups.py) and [results](../c3b/followups.json) use the original archive. Neither changes a registered decision.

### Can gains increase under a diminishing response?

For every rule and all 25 assignments we took successive changes in the probability of naming the opening target, or Alex after silence. These are means over all paths. The columns below use a single named accusation, in percentage points.

| Rule | First to second | Second to third | Third to fourth | Three positive, increasing gains across 25 assignments |
| --- | ---: | ---: | ---: | ---: |
| R | +1.768 | +2.002 | +2.230 | 21 |
| U | −1.614 | −0.708 | −0.420 | 0 |
| W | −0.230 | +0.157 | +0.287 | 8 |

We require each gain and increase to exceed 1e-10 points. W shows two increasing positive gains after the initial decline here. All eight full successes occur with four endorsements in X's lesson cells, where Casey has committed a violation. They give **one effective example** because W ignores lesson, guide and access. The changes are tiny (+0.33364, +0.33670, +0.33847). In the corresponding four-endorsement situation with no violation, W's gains are +0.71863, +0.71875 and +0.71811. Magnitude and curvature are separate. Even learning I passes the ordering check in 25 cells with changes near 0.044 points. This checks a shape in four marginal vote probabilities. It does not establish acceleration within individual trajectories or an accelerating crisis.

### Why did more evidence strengthen an incorrect label?

We first reproduced every frozen classification and pairwise decision on W. For each case we measured U's natural log likelihood minus the best other candidate's. Positive values favor U. These medians cover all 768 reference W cases in X, including unresolved calls. The closest competitor can differ by view, budget and case.

| Groups | Median gap, votes | Median gap, with reports | U calls, votes | U calls, with reports | Calls added / lost |
| --- | ---: | ---: | ---: | ---: | ---: |
| 24 | 0.24 | 1.99 | 105 | 398 | 305 / 12 |
| 48 | 1.62 | 5.48 | 383 | 550 | 192 / 25 |
| 96 | 4.96 | 11.64 | 598 | 640 | 73 / 31 |

At 96 groups the closest alternative with reports was MK in 668 cases. Holding each case's full-data rival fixed (first in menu order on exact ties), decompose the **mean** log gap of +11.16 into votes (+11.99) and reports conditional on votes (−0.83). The one-endorsement groups contributed +1.97 and four-endorsement groups +9.19 in total. The largest contribution per group (+0.835) came when Alex taught the goal, blocked access and had four accusations. Four accusations with secret voting and no lesson favored the alternative for both opening targets (−0.145 and −0.165 per group).

These are descriptive contributions against a rival selected using the same data. Adding reports can change which alternative is strongest and how much weight the other candidates share. That is why a negative conditional contribution can coexist with more U calls. The observer cannot name W. More evidence can widen a gap among available explanations even when all of them miss the generating rule.

## Decisions, uncertainty and reproduction

[All components](../c3b/results.json) use unrounded estimates. L109 to L111 use full finite enumeration at reference settings. L112 to L118 use the 13 preregistered recovery comparisons. The [design](c3b-design.md#registered-recovery-decisions) specifies Bonferroni adjustment for approximate simultaneous 95% coverage, graph-specific Wilson bounds for levels and 384 paired replicate blocks for differences. These intervals measure simulation uncertainty under fixed assumptions. They say nothing about human populations. A verdict requires all its components to pass. Any component wholly outside the allowed range refutes the claim.

The [registration](https://github.com/weklund/mimetic-lab/commit/1e554527a7aae163f0ff5f8edcbc40be375d4db5) preceded [implementation](https://github.com/weklund/mimetic-lab/commit/6a5de934e4b867dc745613fa8a235a4947035e36). Before the study draw, we adapted the learning likelihood to treat a random panel as zero evidence and expanded a graph test from unanimous Alex votes to all paths. The sign of a unanimous lead is unchanged by graph size. These checks left the design unchanged.

The inference process ran in a clean directory with only the masked observations, public design, likelihoods and prediction code. We published the observations, commitment and predictions before verifying and releasing the key. One researcher managed both stages. The blinding is procedural. The [post-reveal audit](../c3b/audit.py) uses C2's response code and sums 16 signal histories explicitly. It independently matched all 1,437,696 classifications and 359,424 pairwise decisions.

- [Observations](../c3b/observations.bin.gz) contain 19,968 shuffled cases × 288 groups, or **5,750,784 groups**. After gzip decompression, each row has 577 unsigned bytes. A graph byte (0 pairs, 1 triple plus isolate) precedes 288 pairs of bytes. The first encodes four ballots as base-three digits in Alex, Casey, abstain order. The second holds eight before and after report bits, first voter first, most significant bit first.
- [Predictions](../c3b/calls.bin.gz) contain 90 unsigned bytes per case. Read in N, C, X order, then 24, 48, 96 groups, then votes alone and votes with reports. Each set contains four cutoffs in descending order followed by the M versus F comparison. Codes 0 to 11 follow [the label order](../c3b/design.py) and 12 means unresolved. The [released key](../c3b/key.json) gives the seed and shuffled row identities. Its digest matches the [commitment](../c3b/commitment.txt).
- [Confusion counts](../c3b/confusion.csv) cover both conditions and each graph separately and together. In the `known` row, coverage and recall use the twelve eligible truth rows. Precision includes false calls on W in its denominator. Accuracy when called uses labeled known cases only. Undefined rates are blank. [Two-rule results](../c3b/pairwise.csv) include wins and ties at every budget.

Use Python 3.12 from the repository root.

```sh
python -m pip install -r eval/e2/requirements.txt
python -m unittest eval.c3b.test_c3b -v
python -m eval.c3b --replay
python -m eval.c3b.audit
python -m eval.c3b.followups --check
```

After review we corrected a latent silent-opening error in C3 and C3b likelihoods. Silence now contributes zero, invalid symbols fail, and tests compare all candidate path laws with the simulator. The registered classifier inputs contain only openings A and C. The separate direct calculation already handled silence correctly. Both frozen replays are unchanged.

Replay regenerates observations and predictions byte for byte after decompression, verifies the key and both CSV files, and checks verdicts and recovery estimates exactly. It permits at most 1e-12 absolute difference in direct enumeration values and interval endpoints across platforms. The one-time generation and freeze commands refuse to overwrite the archive.

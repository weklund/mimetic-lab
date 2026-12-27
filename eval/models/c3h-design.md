# C3h · The Spacing of Influence · Preregistration

[Milestone 26](https://github.com/weklund/mimetic-lab/milestone/26) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/b4cd968aec46725ddff7943cf9c0964f56b31e88)

[Earlier evidence](c3g.md#three-exploratory-analyses-after-review) is known. Under equal total advancement in C3g, the primary linear and convex gaps were 0.72 and 2.11 percentage points. About 17% and 30% of paired histories changed hit status. Those comparisons also moved the first display. We will publish this design and L191 through L215 before implementing the experiment or sampling C3h outcomes. Only combinatorial schedule counts have been calculated for this design.

## A comparison we can make

Suppose a ballot appears one turn after it is cast and disappears from circulation after its ninth turn. Compare showing it at ages **1, 5, 6, 9** and **1, 3, 8, 9**. Both schedules give it four viewers, the same first and last appearance and the same mean age of 5.25. On consecutive updates, one post stays visible. The inner displays are one turn apart in the first schedule and five apart in the second. Call the first **narrow** and the second **wide**, referring only to that inner gap.

Changing the inner gap at fixed endpoints and mean moves the two inner displays by equal amounts in opposite directions. It also changes which voters receive them, the distances from the ends, and potentially the pathways later votes can follow. Our question concerns the total effect of assigning these schedules. The viewers are four different people. No one sees a post twice. Voters have no private memory of posts, no modeled reciprocal intensification of desire and no increase in the weight of a crowd as it grows. The timing choices belong to the lab.

## Exhaustive matching

Take every increasing four-element subset (a,b,c,d) of ages 1 through 11. Partition the 330 schedules by (a, d, a+b+c+d, o), with o the number of consecutive age pairs. A post persists between adjacent panels precisely when its age and age plus one both occur in the schedule. Include blanks. Record the census, with a schedule ID formed by concatenating the four ages using A for ten and B for eleven.

There are 271 strata. Discard the 213 singletons. The remaining 58 contain 57 doublets and one triplet (first 1, last 11, sum 24, overlap 0). Take all unordered pairs within each stratum, including all three in the triplet. This gives 117 distinct schedules, 60 pairs, 44 pairs with one shared post and 16 with none. Orient each comparison by c−b, narrow minus wide. Include the motivating pair above as a named test.

A **sensitivity check** excludes pairs in which either panel draws all its positions from one residue class modulo 2 or 3. Equivalently, require gcd(12, b−a, c−a, d−a) = 1 for each schedule. This leaves 50 pairs. In a cycle of twelve, a lag list of all even numbers, for example, restricts transmission to voters of the same parity. All odd lags instead send votes across parity. The filter screens for aligned positions, a broader condition than disconnected groups. Report excluded comparisons too. The unrestricted set stays primary.

Verify all 240 updates per schedule, including adjacent overlap and total age. Posts 1 through 229 must each reach four distinct other voters before replacement. Opening positions and the last eleven turns have truncated observation windows. Include all turns in every outcome.

## Common process

Keep the [C3g process](c3g-design.md#common-process). Twelve people vote one at a time, oldest slot first, for twenty cycles (240 updates). Each ballot replaces the voter's previous position. At update t, ages j show post dates t−j. Age twelve would be the voter's own position. A new vote starts a new history of displays even if it repeats a choice. The external targets are Alex (+1) and Casey (−1), with abstention zero. In the primary opening, dates −11 through −1 are blank and date 0 supports Alex. In the split opening, randomly arrange five votes for each side and two blanks.

A fair group sign H stays fixed. A private signal x independently matches H with probability 2/3 each turn. Multiply the signed sum of the four displayed votes by 7/4. For a positive lead q use sign U = 1, diminishing W = √q, linear R = q, convex V = q², threshold T = 1 when q ≥ 3 and zero otherwise. Extend by odd symmetry with zero at ties. Normalize each rule to root mean square two on integer leads one through four. O is a separate zero-pressure control. Ballot weights in Alex, Casey, blank order are 2^(y/2), 2^(−y/2), 2 where y = x + normalized pressure. Draw the first cumulative probability strictly exceeding the uniform. Keep voting after a hit.

## Questions and predictions

A hit means all twelve name the same nonzero target after at least one update through 240. In each opening, response family and pair, let n and w be the narrow and wide hit indicators on the same input row. The signed effect D averages n−w. The switch rate Q averages |n−w|. Record the count gained (n only) and lost (w only). Q depends on the shared random draws and measures simulated group histories. It cannot measure the share of people affected by spacing. For hit probabilities p and q, check |p−q| ≤ Q ≤ min(p+q, 2−p−q). The marginals alone generally leave a range of possible switch rates.

For the full summary, average contrasts over pairs **within** each stratum, then equally over the 58 strata. The triplet has the same weight as one doublet. For the restricted summary average the 50 retained pairs equally. Use no data-dependent weights. Report D and Q for every pair and both summaries by rule and opening. A near-zero mean D allows large opposing effects across schedules or histories.

Assign IDs in the order U, W, R, V, T within each row. Each claim requires its criterion **in both openings**, without pooling. All differences use percentage points.

| IDs | Prediction for each response family |
| --- | --- |
| L191 to L195 | D for the motivating 1569 minus 1389 comparison lies in [−5,5]. |
| L196 to L200 | D averaged over the 58 strata lies in [−5,5]. |
| L201 to L205 | D lies in [−5,5] for every one of the 60 pairs. |
| L206 to L210 | D lies in [−5,5] for every one of the 50 pairs that pass the residue filter. |
| L211 to L215 | Q averaged over the 58 strata is at least 10% for R and V and at most 5% for U, W and T. |

C3g motivates approximate equality at matched mean age, including the stronger and more vulnerable prediction that this holds for every pair. Its path changes motivate the switch thresholds. Five points retains the prior practical margin. Ten percent asks whether at least one paired history in ten switches under stronger responses. Frequencies near zero can make absolute differences small, so show hit rates alongside the contrasts. All rules, including negative or unresolved cases, stay in the report.

## Scoring, precision and diagnostics

Use 16,384 independent rows per opening. Pair schedules within a row. The two openings are separate. Compute simultaneous two-sided 95% Hoeffding intervals with a Bonferroni correction for 1,240 distinct estimates, from 2 openings × 5 rules × (60 pairs + 2 summaries) × 2 metrics. Reuse intervals when a claim references an existing estimate. The radius in probability units is span × √(log(49600) / (2 × 16384)). The span is 2 for D and 1 for Q, including the averages taken inside each row. The linearity of averaging permits computing those same estimates from per-pair counts. Half-widths are 3.633 and 1.816 points respectively. Do not use the number of pairs or updates as a sample size. Use the [support check](../feasibility.py) before trials. The margins fit these supports and allow success, without guaranteeing power.

- Reproduce equivalence only when every required interval lies wholly inside the closed band. Refute it if any required interval is wholly outside. A crossing alone leaves the component open.
- For a minimum require the lower bound to reach it. For a maximum require the upper bound to stay at or below it. Refute when an interval lies entirely on the wrong side.
- A refuting component takes precedence. If all pass, mark reproduced. Otherwise retain stated. Never round for a decision. No added seeds or substituted comparisons.

Preserve first-hit time (241 for misses), first target, alignment with H, current and cumulative curves at every turn, hit by 12, terminal unanimity and any hit followed by twelve further unanimous updates. Verify the all-matching-panel control for twelve more confirmations given side, H and rule. These diagnostics have no effect on decisions.

## Sampling, storage and audit

Use Python 3.12 and the [pinned environment](../e2/requirements.txt). Draw row-major float64 uniforms with NumPy PCG64 via SeedSequence([83191, opening, stream]), opening 0 primary and 1 split. Stream 0 has 241 columns. The first is below .5 for H positive, the next 240 are below 2/3 for a match. In split, stably sort twelve stream 1 uniforms per row and use the resulting indices on five +1, five −1 and two zeros. Streams 2 through 7 give 240 ballot draws per row for O, U, W, R, V, T respectively. All schedules share the private inputs and the draws within each rule.

Run O once per opening. Run all 117 schedules for every other rule. That gives 1,172 cells, 19,202,048 histories and 4,608,491,520 ballot updates. Store the opening positions, per-index outcomes, a SHA-256 digest of each cell's full row-major signed ballot matrix, curves, schedule census, counts, intervals and decisions. Keep the ballots reproducible from seeds and hashes to limit repository size. Replay all cells. A separate implementation must regenerate the ballots and check hashes, events, curves and decisions, including a second enumeration of matching pairs. Test failure on corrupted inputs. Document corrections.

These bounds cover Monte Carlo uncertainty conditional on the model. A scheduling experiment cannot validate a theory of human behavior, establish G4 or close #66.

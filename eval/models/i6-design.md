# I6 · When Evidence Repeats Itself · Preregistration

[Milestone 40](https://github.com/weklund/mimetic-lab/milestone/40) · [Identification #68](https://github.com/weklund/mimetic-lab/issues/68) · [Base after #99](https://github.com/weklund/mimetic-lab/tree/928572f27649da5e0df485e8b34be59e2f3a9e69) · [L730–L751](../../claims/claims.yaml)

[I5](i5.md) gives an exact coincidence in the paid coin arm, and separates the two explanations with independent reports of the original cue. What if several reports inherit the same mistake? Can a researcher estimate reliability, distinguish the decision rules, avoid false confidence and decide what to measure?

**Known before implementation.** I5's coincidence and disagreement formula are known. The common-channel argument and the proposed extension to an arbitrary number of reports follow from conditioning. L730–L733 formalize or check these deductions. L734–L751 predict finite behavior that has not been evaluated. Publish this registration and the map before proofs or code. Publish the implementation before running the experiment. Release every outcome and retain failures.

## Data and scope

Use the [I5 static design](i5-design.md). One trial has 512 independent groups, a known arm and one true rule throughout. Each group has its own fair binary state, a private cue X correct with probability 2/3 and a partner display D drawn independently given the state. Each voter sees D and casts one ballot Y. No updating, missingness by choice or behavioral response to measurement.

- B has an unpaid display correct with probability 3/4. Compare learning L with GL, which copies D with probability 8/17.
- C has a paid match and independent coin display. Compare coordination S with GS, which copies D with probability 16/35.
- Both primary rules match D with probability 6/7 if X agrees with D, 3/5 otherwise. Noncopy draws follow X with probability 2/3. The public laws coincide within each pair. An unmeasured group contributes no likelihood ratio.

Before disclosure, form one record R by flipping X with probability h. Each of k reports flips **R** independently with probability e. Draw fresh flags for each group, independent of the voter, cue, display and state. One report flips X with probability u = h + (1−2h)e. Within a group, two error indicators have covariance h(1−h)(1−2e)² and correlation equal to that covariance divided by u(1−u) when defined. The analyst sees D, Y and how many reports agree with D. Their order is ancillary. An audit on a predetermined subset reveals X directly, without using R. This is an ideal reference measurement of the cue, not truth about the state. All assignments are fixed before outcomes and independent of the group attributes.

## Population questions and proof commitments

- **L730.** In Lean, prove that identical finite joint masses of a record and public observations induce identical observable laws after any common conditional channel to an ordered transcript of any finite length, retaining the public observations. Include the full C witness S at h = 4/27 versus GS at h = 0, including the zero-length case. The channel can depend on the public record. It cannot consult hidden X or the generating rule.
- **L731.** Prove the sharp C boundary. Allow h to differ under the two hypotheses in [0,b]. Each uses independent downstream flips at a fixed rate e below 1/2, potentially unknown and different between accounts. Two reports identify e in the population from disagreement 2e(1−e). With equal e the difference in ballot alignment between a confirming and a conflicting report is the clean contrast (27/105 or 19/105) times (1−2h)(1−2e). For b below 4/27, these contrasts cannot match. At or above it L730 supplies a witness for every finite k with the same e. The boundary for unknown e uses k ≥ 2. It is a bound on h, not a universal correlation threshold.
- **L732.** Prove that an independent report made directly from X at a common error rate below 1/2 separates the two C accounts, even when their shared records coincide. Include the perfect audit at error zero. One differing marginal suffices. Guard all three proofs against new axioms. A missing proof stays stated.
- **L733.** Using exact fractions, verify the C witness on every ordered transcript for k = 0 through 6 at e = 0, 1/10, 1/5, 1/2. Verify that observing X breaks it. Check normalization, disagreement, marginal error, covariance and one-report agreement with I5 for both arms and all fitting-grid rates. Report the error correlation at the witness for each downstream rate when defined. Every identity must hold.

## Inference

Keep the nuisance parameters common to a whole trial. Use equal prior rule weights. The **shared** analyst averages the likelihood of the entire sample uniformly over the Cartesian product

- H = {0, 1/20, 1/10, 4/27, 1/5}
- E = {1/20, 7/95, 1/10, 1/8, 3/20, 1/6, 1/5, 1/4, 3/10}.

The **independent** analyst uses H = {0} and the same E. This is the correctly specified family in question 1 and a competing assumption elsewhere. Neither analyst receives the true rate or rule. The grids include the overlap and the matched-error controls. They define discrete priors, not distribution-free guarantees. The analyst sums over X and R once **per group**. Given R the count agreeing with D is binomial with probability 1−e or e. For an audited group, keep only the observed cue term. Use all groups jointly, then average likelihoods, never draw new rates per group. Estimate u by its posterior mean across both rules and all rate choices.

For each truth report forced primary and copier rates, both confident rates and abstention, error among calls (undefined if none), and probability the estimate lies within 0.03 of u. Split forced ties. A confident label requires odds ≥ 19 to 1. These odds are model dependent. Use float64 log likelihoods with log-sum-exp, treating absolute distances ≤ 1e−9 from each log-odds cutoff or the estimation tolerance as equality. Balanced forced accuracy averages correct fractions over both truths. A false copier call below is the fraction of **all primary trials** getting the confident copier label.

## Four questions

1. **Independent repetition.** With h = 0 and e = 5%, 10%, 20%, measure all 512 groups k = 1, 2, 3, 5, 9 times apiece. Report the first tested k clearing both 80% balanced accuracy and 90% probability of estimating u within three points under each truth, using the independent analyst and conservative bounds. Show all k, with no interpolation or monotonicity assumption. Extra reports here cost extra.
2. **Correlated mistakes.** Sweep H at e = 10% for the same k. Also hold u = 20% fixed with (h,e) = (0,1/5), (1/20,1/6), (1/10,1/8), (4/27,7/95). Compare both analyses. These matched groups have identical single-report laws within a rule. Use the proof to distinguish identification failure from finite uncertainty.
3. **False confidence.** In these same cells measure how often primary trials get a confident copying label, how often the analyst abstains and how errors change when allowing shared noise. Contrast nine reports with one and include the matched-error comparison. Additional copies do not create additional voters.
4. **Independent verification.** Spend 512 measurement units at e = 10% and each h in H. Each ordinary report costs one and an exact cue audit costs four, including for a group with no report. Compare 512 singles, 256 pairs, 128 quadruples, 384 singles with 32 of those audited, 256 singles with 64 of those audited, and 128 audits alone. Public observations and enrollment cost zero. Compare balanced recovery under the shared analyst at each h. Report all six designs, with no general cost optimum inferred.

### Predictions

Each row gives two separate predictions in B, C order. Use 512 measured groups except for the budget comparisons. Use e = 10% unless specified. All differences are signed in probability units. Thresholds reflect I5's 80% target, a three-point design advantage, and a material 15-point increase or reduction in false accusations of copying.

| Claims | Question | Prediction per arm |
| --- | --- | --- |
| L734–L735 | 1 | Independent, h = 0, k = 2. Chance of estimating u within 0.03 ≥ 0.90 under **each** truth |
| L736–L737 | 1 | Independent, h = 0, k = 2. Balanced forced accuracy ≥ 0.80 |
| L738–L739 | 1 | Independent, h = 0, e = 20%, k = 5. Balanced forced accuracy ≥ 0.80 |
| L740–L741 | 2 | Shared, h = 10%, k = 5. Balanced forced accuracy ≥ 0.75 |
| L742–L743 | 3 | Independent, h = 20%. False copier rate at k = 9 minus k = 1 ≥ 0.15 |
| L744–L745 | 3 | Independent, k = 5, matched u = 20%. False copier rate at h = 4/27 minus h = 0 ≥ 0.15 |
| L746–L747 | 3 | h = 20%, k = 9. Independent minus shared false copier rate ≥ 0.15 |
| L748–L749 | 4 | Shared, h = 0. Balanced accuracy of 512 singles minus 256 pairs ≥ 0.03 |
| L750–L751 | 4 | Shared, h = 20%. Balanced accuracy of 256 singles with 64 audits beats **both** 512 singles and 256 pairs by ≥ 0.03 |

## Simulation, uncertainty and release

Use Python 3.12, NumPy 2.5.5 and 65,536 trials per arm, design and truth. Generate sufficient counts from exact rational group laws by independent multinomial samples for audited and unaudited strata in that order. Use PCG64, SeedSequence entropy [106041, arm index B=0 or C=1, design index, truth index primary=0 or copier=1]. Index designs from zero in the order of questions 1, 2 and 4, rates outermost in listed order, retaining the first occurrence of each duplicate. Both analysts see the same sample. The generating grid contains 75 distinct designs per arm, including the shared 512-single baseline. No draws until code publication.

Use a simultaneous Hoeffding allowance of 0.011 per unconditional probability, also for their averages or minima, and 0.022 per difference. Fewer than 6,000 two-sided comparisons give family error below 1% by a union bound. This quantifies simulation error alone. Derived conditional error among calls is descriptive. Score unrounded fractions. Reproduce when the lower bound reaches the target, refute when the upper bound is below it and leave other predictions stated. An incomplete run stays stated. No added draws or threshold changes.

Cross-check by explicit ordered cells, exact small-sample Bayesian products, I5 endpoints and independent forward draws of states, votes, record errors, repeats and audits. Audit 65,536 single groups per truth and arm for h = e = 1/10 with k = 5, h = 4/27 with e = 7/95 and k = 2, and h = 1/5 with e = 1/10 and one audited report. Use root 106042 and the same indexing scheme, replacing design index with audit case index. Require each observed cell within 0.015 of its analytic probability. Investigate any discrepancy without changing seeds. Archive integer counts, decisions, exact checks, proof guards, tests and byte replay. This experiment concerns specified decision and measurement rules. It does not identify a person's motive or test G4.

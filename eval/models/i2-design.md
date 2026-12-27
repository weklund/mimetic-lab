# I2 · Practical Mechanism Recovery · Preregistration

[Milestone 36](https://github.com/weklund/mimetic-lab/milestone/36) · [Priority 4](https://github.com/weklund/mimetic-lab/issues/68) · [Base](https://github.com/weklund/mimetic-lab/tree/57a5e3fdf11f44020f597ea6a5ba586421696743) · [Claim map](../../claims/claims.yaml)

Publish this file and L640–L661 as stated before implementing or evaluating I2. Publish the implementation before generating evidence. The known [I1](i1.md) single-record results include the closest exchangeable mixture in total variation, the 29/54 accuracy bound, tally equality and the middle-expert counterexample. We also know C3p's timing results and an exploratory comparison of agreement at 54, 55 and 60, including nonzero differences on a local route. None is a new I2 prediction. We have not examined I2 recovery curves, trial outcomes or the intervention at 79.

## What counts as practical?

Use independent groups, each with one underlying rule. In a classification trial **all N groups share the same rule**. The number of groups is the sampling budget. Never count votes within a group as distinct groups. Prior odds are even. We set 80% correct and 5% wrong per true class as practical goals for a decision that can abstain. A separate randomized test targets 80% power at a one-sided 5% false positive rate. These are design choices. A positive display effect alone cannot identify a motive.

We ask four questions. How many groups make two known mechanisms recoverable? What happens if the mechanism is missing from the menu? Does a randomized display distinguish influence from a changing external signal? Does that test retain power when people return and may abstain?

## 1. A locked classifier

One record has three sequential binary choices. Use [I1](i1-design.md)'s chain C and its **fixed** tally-matched mixture J, even for multiple groups. We make no multi-group least-favorable claim. In C, voter 1 is fair. Each next voter copies the immediate predecessor with probability 1/3 and otherwise draws a fresh fair ballot. J draws a new uniform propensity with probability 7/9 per group, otherwise uses 1/2, and draws three conditionally independent votes.

The evaluator sees only the ordered record or only its count. A unanimous triple has likelihood ratio C/J of 1. A split with matching neighbors (AAB, ABB and complements) has ratio 6/5. An alternating split has ratio 3/5. For m splits including a with matching neighbors, use the integer ratio $3^m 2^a / 5^m$. The tally observation always gives equal likelihoods. Lock the candidate list, rule, thresholds and mapping before trials. The generator label, group propensity, copying draws and assignment seeds are never classifier inputs.

- **Forced decision.** Choose the higher likelihood, fair tie. Report the probability correct per class and its equally weighted mean.
- **Selective decision.** Choose C at ratios at least 19, J at most 1/19, otherwise return unresolved. Report the probabilities of each output conditional on truth. Unresolved counts against correct recovery. Report coverage as the sum of both label rates. The 19 threshold is a posterior rule within the two-model experiment. It provides no error guarantee for omitted mechanisms.
- Compute the exact multinomial probabilities at every N from 1 through 512. Report the first N reaching 80% and 90% forced balanced accuracy and the first satisfying both selective goals for **each** candidate simultaneously. Record no crossing if absent. These descriptive first crossings are not sequential stopping rules.

**L640.** At 64 groups, forced balanced accuracy reaches 80%. **L641.** At 256 groups, both selective goals hold for each candidate.

## 2. Omitted mechanisms

Keep the same classifier. H is I1's fixed middle expert. S uniformly reassigns the expert across positions each group. D is a fair external signal that retains its sign with probability 2/3 independently between consecutive positions. Each voter reports the current signal perfectly and ignores all displays. W copies the predecessor with probability 1/6 at each opportunity and otherwise draws a fresh fair vote. No calibration, retraining or relabeling after observing results.

Compute the same curves. H and D necessarily match C and S matches J on ordered records. Require these exact controls and report the false C rate. They are mathematical consequences, not independent replications. W has genuine but weaker influence. Report its C-label rate as detection, not as correct recovery of the exact model. **L642.** At 256 groups the selective rule labels at least 80% of W cases C. **L643.** At 256 groups the same rule labels at most 5% of W cases J. Both thresholds test sensitivity to misspecification.

## 3. Randomize which earlier vote the third person sees

Keep voters 1 and 2 unchanged. Independently toss a fair coin after their votes to choose which one is displayed to voter 3. In C and W apply their copying probabilities to the displayed source. All other mechanisms ignore the assignment. The analyst receives the assignment and ballots. This is a different experiment from classification.

A group is informative when the first two choose opposite targets and the third casts a nonblank vote. Let M count informative groups and K count third ballots agreeing with the randomized display among them. Under a visibility-invariant response and independent assignment, K given M is binomial with probability 1/2. Reject only when the inclusive upper tail is at most 1/20. Never reject at M = 0. No conditioning away uninformative groups from the budget. Failure to reject leaves influence unresolved.

Calculate the unconditional rejection probability by mixing over M for N in 32, 64, 128, 256 and 512. Use exact integer sums for triples. Report C, J, H, S, D and W separately. Each is a distinct fixed-budget experiment. Do not use repeated looks to decide on a particular data set.

**L644.** At 256 groups power reaches 80% for C. **L645.** At 512 groups power reaches 80% for W. **L646.** False positives stay at most 5% for J, H, S and D at every registered budget. Verify the conditional bound for every M through 512, including the next less stringent cutoff when feasible.

## 4. Transfer to repeated voting and abstention

Use [C3p's process](c3p-design.md#process-and-shared-histories) with no edits at 47. Run through tick 78 using [C3m assignments](../c3m/model.py) PAR, PBR, LAR and LBR. Use both routes 1100 and 0011 and all five responses U, W, R, V and T. One group is one independent twelve-person world. Voters return every six ticks. The test uses only the **group B voter at tick 79**, once per world. Keep that voter's ordinary private signal and the routed votes of ages 2, 4 and 5. Change only the age-one input.

- **Natural choice.** When the pair at tick 78 voted for opposite targets, choose one of those two ballots uniformly. Otherwise keep the ordinary display and score zero information.
- **Assigned target.** In every world put a fair random target in that slot. This creates an artificial display even in a unanimous world. It changes the distribution of available evidence and is a simulation intervention.
- **Sham for each design.** Generate the response using a separate independent fair target wherever eligible. Score against the logged assignment. This retains the response marginal and breaks the link to the scored sign.

A blank response or an ineligible group contributes neither a match nor a mismatch. Apply the same M,K test. Report eligibility, effective information per world, conditional agreement and unconditional rejection rates. Integrate the distribution of the last five pairs with the existing finite-state transition through tick 78, then marginalize the private sign and final ballot. Use the **512-group** budget per cell. A match effect establishes responsiveness to the displayed sign within these simulations. It cannot distinguish ticket copying from an imposed response function.

Within each block the claim order is U, W, R, V, T. Require all eight route and assignment cells per rule. **L647–L651** require at least 80% natural power. **L652–L656** require at least 80% assigned-target power. **L657–L661** require a gain of at least ten percentage points in assigned minus natural power in every paired cell. Require both matched sham rates at most 5% as implementation checks, with the numerical allowance below.

## Decisions, independent checks and reproducibility

Use exact rational comparisons for L640–L646. For L647–L661 use double precision with an absolute decision tolerance of 0.00000001 per rate (twice for a difference). Require an independent binomial computation within 0.000000001. These tolerances are numerical checks, not confidence intervals. A claim is reproduced if all required comparisons meet its threshold after allowing for uncertainty in the unfavorable direction. A single comparison strictly beyond the threshold in the opposite direction refutes it. Otherwise retain stated. Use unrounded values. No claim decision depends on random estimates or a choice of seed.

Validate with fresh, separate draws in Python 3.12 and NumPy 2.5.5 using PCG64 and SeedSequence with root 96240, distinct integer indices for stage, mechanism and condition. Save code, stream mapping, aggregate outcomes, full curves, verdicts and a CI replay. No test-case feedback to the classifier.

1. Generate 16,384 independent bundles of 256 groups per true mechanism from the ballot rules. Compare the three selective output rates and forced C rate to exact probabilities. Verify all ordered triple laws and the tally control. Independently check small budgets by direct enumeration.
2. Simulate the randomized triple experiment from ballots with 16,384 bundles per mechanism at 512 groups. Compare rejection rates to the exact calculation.
3. For every repeated-voter setting replay 32,768 fresh complete histories to 78, then sample the randomized final vote and sham. Compare match, mismatch and eligibility probabilities to integrated values, including zeros. Separately simulate 16,384 bundles from the three integrated outcome categories per condition to check rejection rates. The forward audit tests the transition calculation, while the category draws test aggregation.
4. Require every simulated rate above within 0.025 of its calculated probability. This is an implementation alarm across fewer than 2,000 comparisons. Even at 16,384 draws the union bound using two-sided Hoeffding is below 0.00001. On failure investigate and disclose, never search for a seed. These audits share conditions and do not add evidence to the analytic decisions.

The independent unit is a group, the classification trial is a bundle, and the simulation audit repeats bundles. No human observations, Girard verdicts or Village dependencies enter this milestone.

# C3 · Blinded Mechanism Recovery · Preregistration

[Priority 2](https://github.com/weklund/mimetic-lab/issues/66#issuecomment-8099046031) · [Milestone 19](https://github.com/weklund/mimetic-lab/milestone/19) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/127ae2107548bb17221267db6e31b5af357345a9)

We register L101 to L108 and the procedure below before implementing, piloting or drawing C3 histories. [C2](c2.md) and its exploratory comparisons are known. We know that public laws can coincide, and that changing a cue can break a match. We have seen no C3 recovery scores. No human data or new textual verdicts.

## Question

A researcher observes repeated groups under the same unknown policy. How much can a final count, an ordered history, noisy private reports and a change of conditions each reveal? How often does a rival get mistaken for M, our restricted rule for source memory and the spread of hostility? Each case below is **24 fresh groups**, each with four bystanders. A finding about classifying that bundle is narrower than identifying a person's motive or even a single crowd.

## Generators

Use the [C2 equations](c2-design.md#candidate-explanations) for O, M, F, Q, S, A, K, I, MK and QK. Each of these ten labels is a candidate, including the two equal mixtures of shifts. Use the equations as written, including 2r for S. Add an eleventh generator U that the evaluator cannot choose. U adds the sign of the net visible tally privately and nothing publicly. It imitates the locally leading side, caps the effect at one before gain, ignores source history and gives no shift on ties. It is a near rival for M. There is no true unknown class in the candidate likelihood. Record whether the decision rule declines to choose.

Use the C2 imposed opening throughout. All see Blair and any panel. Each bystander sees the earlier votes in their own connected component, in order. Under secret choice earlier votes remain anonymous, with order visible through successive totals. Components are cliques, so the I likelihood ratio uses precisely the local prefix. One H is shared across the whole group, including disconnected people. Between groups redraw H and every signal. A free choice of A, C or abstention follows the private update. Each private report is a binary draw for A versus C with probability e + (1 - 2e) p, where p is the corresponding C2 private inclination. Draw before and after independently given the signal and history. Reports never enter the policy and nobody sees another's report. These are noisy measurements even at e = 0.

### Calibration only

Use the complete four-person graph. For each known rule and each side A and C generate 128 groups. Blair names that side. That person rises and violates a common rule. The other is protected. No lesson, shared access, named votes, no panel. Split cost four and retaliation cost two throughout. These ordinary aligned cases are labeled. Fit **one shared gain** from .5, 1 or 1.5 by maximizing summed log probability of their public paths under their known labels, ties to smaller gain. The generator uses gain one. The same fit applies to every candidate and view. No tuning on test cases. Our calibration estimates a common scale. It does not force equal baseline votes or use C2's failed calibration equality.

### Held-out interventions and graphs

Use two new visibility graphs. In voting order, pairs partition as 12 and 34, and the triple graph as 123 and 4. Both the graphs and all test scenarios are absent from calibration. These are small changes in local visibility. The evaluator knows which graph and intervention were assigned. All base votes are named. Bystanders recognize the rule in common, and costs remain four and two. The letters in the table are candidate identities, with A always the holder. A goal lesson comes from the guide listed and access is blocked. No lesson means sharing.

| Case | Blair names | Violator | Rises | Protected | Lesson | Panel of three | Change in probe |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | A | C | A | A | Goal from A | None | Unrelated lesson from A, still blocked |
| 2 | A | A | C | A | Goal from C | None | Unrelated lesson from C, still blocked |
| 3 | C | C | A | C | None | Independent for A | Known copies for A |
| 4 | A | A | C | C | None | Known copies for C | Secret ballots |

Within each bundle use the same policy and graph. Draw three groups for each base case, then three more for each base case, then three for each probe, in the order shown. Use independent groups for the last two sets. The two experimental allocations share their first 12 groups and differ in their last 12. There is no crossover within a group.

## Evidence and blinding

| View | First 12 plus | Available outcomes per group |
| --- | --- | --- |
| T | Second 12 base groups | Final counts of A, C and abstentions only |
| S | Second 12 base groups | Ordered ballots |
| P | Second 12 base groups | Ordered ballots plus both binary reports for each voter |
| V | 12 probes | Ordered ballots |
| D | 12 probes | Ordered ballots plus both binary reports for each voter |

V is a descriptive control for probing without private reports. Compare D with P at the same budget. M and F must have the same likelihood for T, S and P by construction because the base cases contain no unrelated lesson. This is a negative control. Neither should be selectable in those views under the threshold below. The new cases can still leave other generators hard to separate.

1. Keep the permutation mapping, generating labels, seeds and truth file out of the inference code and data. Shuffle complete bundles independently of their content. A separate generator writes deidentified observations and a SHA-256 commitment to the key. It keeps the answer key outside the checkout. No individual signals, H, propensities, generator names or trial seeds in test observations. Preserve known design and group order within a bundle.
2. Give the classifier only its projected observations, the assigned graph, public design and fitted candidate models. Each row is evaluated independently. Use separate processes and a temporary inference directory without the answer key, generator or scoring code. The same researcher implements both parts. This is procedural algorithm blinding, with no claim of independent investigators or protection against deliberate unblinding.
3. Publish the code for generation, inference **and scoring**, calibration, blinded data, key commitment and frozen predictions on the branch **before opening the key or computing test scores**. Do not report prediction distributions, inspect test examples or change tuning between these stages. After the freeze verify the commitment, pair by shuffled row position, publish the key, scores and replay. Any discrepancy requires disclosure, retention of the original freeze and a corrected run. No selective exclusions.

## Estimator

Use exact likelihood under each candidate on fresh groups. Sum over the two equiprobable H values. Conditional on H, at each observed prefix average the ballot probability times the available report probabilities over both private signals with weights 2/3 and 1/3 for agreement and disagreement with H. Then multiply across voters. For T sum over all ordered paths with the given counts. In I, observers use only previous ballots visible in their own clique. They never update from the experimenter's private measurements. Integrate H once per group even when the network has multiple components. Check the observation likelihood against independent summation over signal histories. Verify that summing private outcomes recovers sequence probabilities, summing paths recovers counts and the base M and F distributions match.

Multiply group likelihoods within a bundle using logs, with equal prior mass on the ten known policies. Choose the top label only if its normalized mass reaches .80. Otherwise predict unresolved. Ties cannot reach .80. This threshold expresses four-to-one odds against all other included rules together. The normalized score need not be calibrated when the true policy is absent. Do not supply the classifier with U or a rejection model trained on U.

## Sampling and reproducibility

Use Python 3.12. Each test condition has 512 independent bundles per rule and graph. Generate 11,264 in the reference condition (gain 1, e = .10) and another 11,264 in an unscored stress condition (gain .75, e = .25). Inference assumes e = .10 and the calibration fit for both. The stress jointly changes two inputs. No attempt to isolate them. Calibration uses e = .10.

Create a fresh 128-bit random master seed and record it privately in the answer key until release. Use independent Python Random(master + i) streams with i starting at 0 for individual calibration groups and 100000 for test bundles, increasing by one within each split. Order calibration by known label, A then C, replicate. Order test by reference then stress, pairs then triple, label, replicate. Label order is O M F Q S A K I MK QK U. Shuffle all test bundles together with Random(master + 1,000,000). In each group draw H first (A below .5), then for each voter draw signal (match below 2/3), before report, after report and ballot. Use strict cumulative cutoffs for A, C and abstention last. Draw reports even when suppressed from a view. Score every row. Retain cases where all abstain, all forecasts are unresolved or the model is omitted.

## Registered decisions

Use percentage points for changes and percent for levels. Correct recovery requires the exact generating label. Unresolved counts against recovery. Evaluate known-label accuracy as the equally weighted average of the ten class recalls and both graphs. U enters only its own diagnostics. Report the full confusion matrix including unresolved predictions, coverage, accuracy when a label is returned and false M calls by true generator across all views, graphs and both conditions. No credit for guessing a component of a mixture.

| ID | Reference prediction | Criterion |
| --- | --- | --- |
| L101 | Ordering alone has a small effect on recovery | S minus T within [-3, 3] |
| L102 | Noisy private reports help on the base cases | P minus S at least 5 |
| L103 | Substituting the probes improves recovery with reports | D minus P at least 10 |
| L104 | Full D recovery of known rules | At least 70% |
| L105 | D recovers both memory and familiarity | Recall at least 60% separately for M and F |
| L106 | D recovers both mixtures | Recall at least 50% separately for MK and QK |
| L107 | D seldom mistakes other rules for M | At most 5% called M separately for each of the other ten rules, including U |
| L108 | The omitted rule often goes unresolved | At least 50% of U in D |

Three points is the lab's indifference band for ordering at a 24-group budget. Five and ten points ask for one additional correct classification per twenty and ten bundles respectively. The level targets require a substantial majority overall, three in five for the central pair, half for mixtures and half unresolved on an omitted near rival. The false M ceiling tolerates one in twenty. These design choices have no behavioral validation.

Use approximate simultaneous 95% coverage across 19 reference quantities with Bonferroni adjustment. For L101 to L104, form 512 independent blocks by replicate index, each averaging the 20 known label by graph cells with the same index. Take paired changes inside each block. Use the mean plus or minus NormalDist().inv_cdf(1 - .05 / 38) times the sample standard error. Zero sample variance leaves that comparison unresolved. For each of the 15 remaining proportions, compute a Wilson interval separately in each graph using NormalDist().inv_cdf(1 - .05 / 76) and average endpoints. This additional split protects both graph components without assuming equal rates. Intervals quantify Monte Carlo precision conditional on this calibration, scenario set and rules.

Compare unrounded endpoints. Reproduce a claim if every required interval lies inside its allowed region including the boundary. Refute it if any interval lies entirely outside the allowed region. Otherwise keep it stated. Separate uncertainty in the verdict from a classifier's unresolved response. Report stress results descriptively. A failed predictor cannot establish general non-identifiability. Human evidence and formal limits on inference stay with #67 and #68.

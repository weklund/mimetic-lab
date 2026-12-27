# I5 · Imperfect Private Evidence · Preregistration

[Milestone 39](https://github.com/weklund/mimetic-lab/milestone/39) · [Priority 4](https://github.com/weklund/mimetic-lab/issues/68) · [Base after #98](https://github.com/weklund/mimetic-lab/tree/8716c0cd5124d74b08e10cce81cf4197a70b6a0d) · [L710–L729](../../claims/claims.yaml)

[I4](i4.md) found two pairs of rules that assign the same probability to every public record. Adding a perfect record of private evidence gave over 85% balanced accuracy in each pair at 512 groups. What survives when we can collect only some reports, when the reports contain mistakes, and when we do not know how often those mistakes occur?

**Known at registration.** The channel identities below, including the constructed coincidence at 4/27, follow by algebra. L710–L713 check them. The perfect and public endpoints come from I4. The 16 predictions L714–L729 concern unevaluated finite comparisons. Publish the design and claims before implementation. Publish the computation before generating the evidence. Report every decision, including failures.

## What the analyst observes

Keep the [I4 model](i4-design.md) fixed. One trial uses one of two specified rules in one known arm for 512 independent groups. Each group draws a fair state T and a private cue X correct with probability 2/3. A committed partner chooses D independently of X given T. The participant sees D and casts one ballot Y. The only public observations per group are D and Y and the common arm. There is no updating.

| Arm | Display | Primary rule | Rival |
| --- | --- | --- | --- |
| B | Correct with probability 3/4, no bonus | L samples the posterior over T | GL copies D with probability 8/17 |
| C | Independent coin, matching bonus | S weights cue agreement by 2 and display agreement by 3, multiplicatively | GS copies D with probability 16/35 |

A noncopy draw follows X with probability 2/3. Both primary rules in their assigned arms match D with probability 6/7 if X agrees with D, 3/5 otherwise. The analyst knows the candidate pair. Identifying a rule here has no implication for G4 or the motive of an individual person.

Choose exactly M of the 512 groups uniformly without replacement, independently of all signals, rules and choices. M takes values 0, 128, 256, 384 and 512. For these groups record Z before showing D. Z flips X independently with probability e in {0, 1/20, 1/10, 3/20, 1/5, 3/10, 1/2}. Recording has no effect on the voter. The other groups have a missing flag and a public record. Neither X, T, the error indicators nor the generator reach the classifier. This design fixes coverage. It does not model selective nonresponse, recall after voting or reactivity.

## What can be identified in principle?

Enumerate the law of (Z,D,Y) with exact fractions. Compare every cell. For the two-report diagnostic, draw Z and Z' independently conditional on the **same** X at the same error rate and retain (Z,Z',D,Y).

- **L710.** In each pair the public laws coincide. On the grid, one measured record has total variation distance (1−2e) times its perfect-cue distance. Each cell is affine in e and the clean differences for opposite Z sum to zero at each D,Y. At e = 1/2 the reported sign is uninformative.
- **L711.** In B, P(Z = D) = 7/12 − e/6 under either rule. Check the intercept and slope exactly and require positive clean distance. Even if rival accounts posit different unknown error rates in [0,1/2), matching this marginal forces the same rate, leaving the ballot laws different.
- **L712.** In C, P(Z = D) = 1/2 throughout. With error unknown but bounded in [0,u], the sets of possible laws first meet at u = 4/27. Check the full law of S at e = 4/27 against GS at e = 0. To check minimality, the clean differences in match probability between confirming and conflicting reports are 27/105 and 19/105 respectively. Error multiplies each contrast by 1−2e. Below that bound even the smallest S contrast exceeds the largest GS contrast. This allows a different nuisance parameter under each explanation. It does not say two rules coincide at the same known error.
- **L713.** The second report separates those two accounts. Verify the disagreement polynomial 2e(1−e) for both rules of each pair by exact coefficients or at three distinct rates and compare the two-report laws at the witness. On [0,1/2) this probability increases strictly. This is a population diagnostic under independent errors. There is no finite-sample fit of an unknown rate here.

## How well can we recover the rule?

For each pair and grid cell compare the two likelihoods at the true e (calibrated). At M = 512 also score every true e using the perfect-report likelihood (naive). In C include e = 4/27 at M = 512 for both classifiers as a diagnostic. The registered decision rules take an assumed rate and observed cells only. Use equal priors. Forced choice splits ties equally. A confident call requires the chosen likelihood to be at least 19 times the other (posterior at least 95%). Otherwise withhold the call.

For each truth archive both forced outputs, both confident outputs, the unresolved rate and the fraction wrong **among calls**, undefined for zero calls. Balanced forced accuracy averages the two correct forced rates. A wrong call rate uses all trials unless explicitly conditioned on a call. At zero coverage or at a calibrated fair report, forced accuracy is 1/2 and every selective decision is unresolved. A naive classifier can still make calls on noise.

Public-only groups cancel in both likelihoods, and exchangeability allows putting measured groups first. By sign symmetry the four counts of (Z = D, Y = D) suffice. Sum over all counts, including random numbers of confirming reports, with exact integer multinomial weights under each truth. Use the assumed law to place decision boundaries and the generating law to assign mass. Cumulative sums are allowed. Use exact fractions before rounding. No tuning, optional stopping, or simulations to decide a claim.

Each row gives **two predictions**, B first and C second. Use calibrated likelihoods unless specified. A prediction below its minimum or above its maximum is refuted. An undefined conditional rate fails its prediction. A missing computation leaves a claim stated.

| Claims | Measurement and comparison | Required result per pair |
| --- | --- | --- |
| L714–L715 | M = 512, e = 5% | Balanced forced accuracy ≥ 80% |
| L716–L717 | M = 512, e = 10% | Balanced forced accuracy ≥ 80% |
| L718–L719 | M = 384, e = 0 | Balanced forced accuracy ≥ 80% |
| L720–L721 | M = 384, e = 5% | Balanced forced accuracy ≥ 80% |
| L722–L723 | 256 clean reports versus 512 at 15% error | First minus second balanced forced accuracy ≥ 2 percentage points |
| L724–L725 | M = 512, e = 20% | Calibrated minus naive balanced forced accuracy ≥ 5 points |
| L726–L727 | M = 512, e = 10% | Error among confident calls ≤ 10% separately under both truths |
| L728–L729 | M = 512, e = 20%, naive | Confident copier label in ≥ 20% of all primary-rule trials |

## Independent checks

Verify sign symmetry, normalization, channel endpoints and the I4 public and clean baselines. Compare exact decision probabilities to direct enumeration of short ordered bundles including unmeasured groups. Test ties and the inclusive likelihood threshold. Check that calibrated balanced accuracy cannot decrease when adding independent records or reducing noise. Check the naive C witness against the clean GS decisions.

Simulate fresh T, X, D, Y and recording errors with Python 3.12, NumPy 2.5.5, PCG64 and SeedSequence root 98517. Use separate streams by pair, condition and side. For each pair and truth use 16,384 trials per (M,e) in (384,5%), (512,10%), (512,20%) and (512,50%), plus (512,4/27) for C. Compare both forced and all three selective output rates for the calibrated classifier, plus the naive classifier at full coverage using the same draws. Award fractional tie credit. Archive stream indices and counts. Require all 160 gaps ≤ 0.025. The two-sided Hoeffding union bound is below 0.000001. Investigate discrepancies without replacing seeds. Include unit tests, byte-for-byte replay and CI.

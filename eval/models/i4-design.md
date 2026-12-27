# I4 · Why Do People Follow? · Preregistration

[Milestone 38](https://github.com/weklund/mimetic-lab/milestone/38) · [Priority 4](https://github.com/weklund/mimetic-lab/issues/68) · [Base after #97](https://github.com/weklund/mimetic-lab/tree/562ebc597fb640dce89fd20a5f2dd036178ecd7c) · [L687–L709](../../claims/claims.yaml)

[I2](i2.md) and [I3](i3.md) detect sensitivity to displayed choices, including under partial control. Here we isolate a single decision. Can a randomized experiment distinguish a person who copies from one who learns from another vote or has a reason to coordinate? What information must the analyst retain? Can a more flexible imitator defeat the experiment?

**Known before implementation.** We deliberately calibrated the three rules to coincide in one public experiment. The one-record laws, their aliases and the selective copying constructions below follow by algebra. L687–L691 and L704–L705 are seven exact model checks. They are not unexpected discoveries. We have not evaluated the finite-budget recovery, misspecification or augmented-record accuracies. The other 16 claims are predictions. Publish this plan and the stated claims before implementation, then publish the computation before generating evidence.

## A choice with two possible targets

One independent group supplies one record. Sample a fair binary state T, the correct target. A private cue X equals T with probability 2/3. A partner has already committed to a target D. Conditional on T, draw D independently of X from a source with known accuracy r. Randomize source type and the availability of a matching bonus independently of the state and cue, balancing the assigned arms within each trial. In a subset of arms use equal counts per included arm and uniformly shuffle group assignment. The observer records arm labels. Fresh groups are used throughout.

| Arm | Partner | Reward for matching a revealed choice |
| --- | --- | --- |
| A | Reliable, r = 3/4 | On |
| B | Reliable, r = 3/4 | Off |
| C | Fair coin, r = 1/2 | On |
| D | Fair coin, r = 1/2 | Off |

The letter D in a formula denotes the displayed sign. Arm D is the coin without pay. The participant knows the assigned conditions. **A reliable sign is marginally fair but correlated with truth.** Only the coin arms assign a sign independent of truth. Separately compare revealing and concealing the same kind of choice by a fair random visibility assignment. The experimenter always logs the partner choice, even if hidden. When hidden there is no matching bonus and every rule uses the private fallback. This contrasts a bundle of visibility and any enabled incentive. Arm B isolates revelation without pay for a reliable source.

After the partner commits the participant chooses Y once. No abstention, feedback, changing partners or repeated participants. The private fallback draws Y = X with probability 2/3 and the opposite otherwise, using fresh randomness. A cue and a fallback vote are distinct. The public record contains the arm, visibility flag, D and Y. Neither T nor X, beliefs, private randomization or true rule reach the public classifier.

## Three specified decision rules

- **I · imitation.** With probability 8/17 copy D literally, otherwise use the fallback. The copying rate ignores source type and incentives. It is chosen to match the reliable-source posterior sampler's public agreement in A.
- **L · informational learning.** Use a fair prior and the two conditionally independent signals. Draw a vote from the posterior over T. For each possible target multiply the private likelihood by the partner likelihood, then normalize. Ignore the reward. Thus a voter can choose the less probable target.
- **S · strategic coordination.** Take the partner's action as fixed. A noisy best response assigns score ln 2 for following X plus ln 3 for matching D when paid. Choose with probability proportional to the exponential of the score. The participant values the private cue and a coordination payoff and ignores source reliability. This is a unilateral response to an already committed partner. No claim about equilibrium selection.

All rules are stylized restrictions on behavior. In particular only L uses reliability to infer truth and only S changes incentives in its objective. Labels do not assert what real people believe. G4 is context only. This study uses neither human data nor Village agents.

## 1. Exact identification

Enumerate the full joint law of T, X, D and Y with rational arithmetic for every arm and visibility condition. Marginalize to the available record. Compare **every cell**, including both matching directions and both mismatches. Report revealed minus concealed agreement with D, all pairwise total variation distances (half the sum of absolute probability differences), and which pairs of public laws coincide for all 15 nonempty arm subsets. A fixed design distinguishes two hypotheses in distribution if they differ in at least one included arm. Repetition cannot separate identical laws.

When r = 3/4, X agrees with D with probability 7/12. Fallback agreement is 19/36. L matches with probability 3/4 by posterior sampling. Solving c + (1−c)19/36 = 3/4 gives c = 8/17. When paid, S uses the same relative weights as L with a reliable source. These calibration choices make a positive visibility contrast compatible with all three rules.

| Claim | Required public laws for shown choices |
| --- | --- |
| L687 | A gives identical laws for I, L and S and a positive alignment effect for each. Check concealed equality too. |
| L688 | AB, varying pay only, gives I = L with S distinct. |
| L689 | AC, varying reliability only, separates all three, with I versus S total variation in C strictly between zero and 0.01. |
| L690 | AD, changing both together, gives L = S with I distinct. |
| L691 | BC and ABCD each separate every pair. |

## 2. Finite samples and sensitivity to weaker responses

Each trial shares one true generator. Use revealed choices throughout this section. Compare A, AB, AC, AD, BC and ABCD at total N = 16, 32, 64, 128, 256 and 512 independent groups. Each design gets the **same total** at each budget. By sign symmetry the number of matches per arm suffices for the three public likelihoods. Use the full arm labels. Never pool across arms. Truth selects a generator outside the decision procedure.

Lock equal prior probabilities and the three candidates I, L and S. Forced choice selects the largest likelihood, splitting ties uniformly. Selective choice requires likelihood at least 19 times the **sum of both other likelihoods**, equivalent to posterior probability at least 95% under this menu. Otherwise abstain. In both cases report the full output distribution conditional on each generator. Abstentions count against correct recovery and stay in the denominator for errors. Also report the average forced accuracy under equally likely candidates. No repeated looks, fitted thresholds or retraining.

Sum the products of binomial masses over all match counts with exact integer weights. Factors common to all three candidates may be cancelled. At full strength, the selective goal requires at least 80% correct and at most 5% wrong separately under **each** generator. The forced goal requires at least 80% correct per generator.

- **L692–L694** require the forced goal in AC at 512, BC at 128 and ABCD at 128 respectively.
- **L695–L697** require the selective goal in AC at 512, BC at 256 and ABCD at 256 respectively.
- **L698–L700** require BC to exceed ABCD in selective correct rate by at least five percentage points at 128, one prediction each in I, L, S order. Removing the common arm gives more observations in B and C, but also loses D.
- **L701–L703** use ABCD at 256, one per family in I, L, S order. In each group independently toss a fair coin between the specified rule and the fallback. The classifier still uses the three original likelihoods. Require at least 80% selective calls for the generating family and at most 5% for other families. This measures family attribution when the exact model is missing. Archive all three weakened rows even if the rule abstains.

## 3. A stronger imitation challenge

Allow copying propensity to depend on the public conditions. GL copies with probability 8/17 on reliable displays and zero on coin displays. GS copies only when paid, at 8/17 for reliable displays and 16/35 for coin displays. Each uses the fallback otherwise. Both flip literal copy coins independently of X and T. These are constructed rivals. The rate 16/35 solves c + (1−c)/2 = (6/7 + 3/5)/2 for the paid coin. A condition-dependent copying propensity can be calibrated to match public agreement without computing a posterior or optimizing rewards.

**L704 and L705** require exact public equality for L versus GL and S versus GS respectively in all four arms, shown and hidden. Each also requires that revealing either T or X separately to the analyst break the corresponding equality in a designated shown arm, B for learning, C for coordination. Measure one-record total variation for each view. The cue is perfectly recorded before the display. The state is learned by the analyst after the choice. Neither measurement changes behavior. These assumptions warrant separate testing before any application.

For each pair in its designated arm compare public only, public plus T and public plus X at the six budgets above. Use the optimal two-way forced decision with equal priors. Sum the larger of the two probabilities for every possible bundle and divide the total by two. For enhanced records group by whether the extra sign agrees with D and count matches in both strata. The sample size in each stratum remains random. The extra sign has the same marginal distribution under both generators. Use exact binomial weights and allow cumulative tails.

**L706–L709** require at least 80% balanced pairwise accuracy at 256 groups, in order L versus GL with T, with X, then S versus GS with T, with X. These are pair-specific comparisons. The analyst does not know which pair to use in a general population.

## Decisions and checks

Use exact fractions for every claim before rounding. Each conjunction must pass all conditions. A failed condition refutes its claim. A missing computation leaves it stated. No simulated frequency decides a claim. Report all failures, the complete confusion matrices, exact one-record laws, distances, power of discrimination and replay instructions.

- Verify normalization, sign symmetry, hidden and payoff controls, the posterior and payoff rules, sufficient statistics and all aliases. Compare the compressed classifiers against direct enumeration of small ordered records, including ties and the inclusive posterior boundary. Check augmented accuracy against direct bundles.
- Independently simulate 65,536 fresh records for each of the five full-strength rules, four arms and both visibility conditions. Compare all 16 joint cells. Use 16,384 independent trials per generator and registered design at N = 128 and 512 for the primary rules, plus the three half-strength cases at 256. Generate latent signals and choices before scoring. Check each of the three forced and four selective output rates. Also check the four enhanced pairwise accuracies at 256 with 16,384 trials per true side, averaging the two sides equally. Give fractional tie credit.
- Use Python 3.12 and NumPy 2.5.5, PCG64 with SeedSequence root 98417 and distinct stage and condition indices. Archive the mapping and counts. Require every simulation gap at most 0.025. With fewer than 1,000 comparisons and at least 16,384 independent bounded draws per check, the two-sided Hoeffding union bound is below 0.000003. On failure investigate and disclose, with no seed selection. Include unit tests, evidence replay and a CI job.

# I3 · Partial Display Control · Preregistration

[Milestone 37](https://github.com/weklund/mimetic-lab/milestone/37) · [Identification #68](https://github.com/weklund/mimetic-lab/issues/68) · [Base after #96](https://github.com/weklund/mimetic-lab/tree/d2c38a8d13be647dc6c9443d6af6981531e605e7) · [Claims L662–L686](../../claims/claims.yaml)

## What can a limited intervention buy?

[I2](i2.md) established both endpoints. With 512 independent worlds, selecting a ballot when the last pair opposed one another had 47.37–71.33% power. Assigning a target everywhere gave over 99.8%. We know the I2 setting-level results. Neither endpoint counts as new evidence here. We have not evaluated the intermediate policies, delivery failures or doubled natural budget. Publish the plan and claims before implementation, then publish the computation before trials. Keep both commits in history.

1. How often must we supply a random target when the latest pair offers no choice between two targets?
2. At the same expected cost, does it matter which histories get those offers?
3. Can extra control actually hurt detection? Does a policy still work when some assignments never reach the voter?
4. If we refuse artificial targets altogether, will doubling the number of worlds suffice?

The outcome is power against the specified response rule. A display effect could arise from imitation, learning or strategic coordination. These experiments cannot distinguish motives, test G4 or make claims about people. No Village machinery enters the study.

## Histories and unit of analysis

Use [I2 §4](i2-design.md#4-transfer-to-repeated-voting-and-abstention) unchanged through tick 78. Each independent world contains twelve returning voters. Use C3p with one simultaneous pair at each tick and no timing edits, response U (sign), W (diminishing), R (linear), V (convex) or T (threshold), route 1100 or 0011 and earlier assignment PAR, PBR, LAR or LBR. These are 40 separate settings. Each trial has 512 worlds in **one** setting. Score only B at tick 79, once per world. Keep the private evidence process and the three older inputs at ages 2, 4 and 5. Let h be their signed sum. Preserve the ordinary routed age-one ballot as a fallback, including a blank.

When the two votes at 78 are opposite nonblank targets, always choose one fairly and show it. This natural randomization is available at no artificial cost. Otherwise the pair is **nonopposing**, including any blank. A policy may offer a fair artificial target or leave the ordinary input untouched. An artificial offer consumes one unit even if the target matches the ordinary ballot or never arrives. No offer in a nonopposing world means zero information. Count every world against the sample budget.

## Equal expected cost, different histories

For each integer p from 0 to 100 use an expected offer fraction p/100 **among nonopposing worlds**. Report the unconditional fraction and expected number of offers per trial too. This is a budget in expectation. Decisions are independent across worlds, with no quota or early stopping.

- **Uniform** offers with probability p/100 independently of the older inputs.
- **Close first** fills strata by increasing |h|, 0, 1, 2, 3.
- **Strong first** reverses that order.

For each priority policy, compute the stratum masses among nonopposing worlds in the specified model. Fill earlier strata completely and the boundary stratum with an independent coin giving exactly the remaining expected mass. Skip empty strata. These policies assume known population frequencies for calibration. They require only the pair, |h| and fixed probabilities at decision time. No policy uses the private sign, future response or future ballots. The three policies must agree at both endpoints for a fixed delivery rate. At 100% with full delivery the natural sign is already fair, so keeping it on opposing pairs recovers the I2 assigned-target law.

After eligibility is determined, draw and log a fair target independently of all response randomness. On opposing pairs this is the chosen ballot. Natural displays always arrive. For artificial offers compare full delivery with an independent 50% chance of delivery. On failure show the ordinary routed input. **Score against the original assignment even on failure.** This estimates sensitivity to an offer. Restricting analysis to delivered targets would answer a different question.

## Test and curves

Let M count randomized worlds with a nonblank final response. K counts those responses agreeing with the logged target. Use I2's one-sided inclusive binomial tail at 5% conditional on M, with no rejection at zero. Under the sharp null the display has no effect on the ballot, including whether it is blank. The fair target is independent of the response conditional on history and selection, so the conditional null match probability is 1/2. The test measures excess alignment. A change in who abstains can also change alignment.

Propagate the distribution of the last five pairs through 78. Integrate the offer, target, delivery, private sign and ballot to obtain unconditional match and mismatch probabilities a and b. For each setting mix the rejection probability over M ~ Binomial(N, a+b) with K given M ~ Binomial(M, a/(a+b)). Use zero power for a+b = 0. **Mix world probabilities before computing power.** Averaging powers of trials run under separate policies would answer another question.

Archive every grid point, including both delivery rates, the response and sham powers, the informative and eligible fractions and agreement conditional on information. Eligibility here means a randomized display or offer, irrespective of delivery. Also archive policy probabilities by stratum so reviewers can check the allocation. For each curve report the first grid point clearing 80% power and the first above which every remaining point also clears 80%, including that point. Record missing crossings explicitly. Also apply these definitions to the minimum power across all eight settings of each rule and across all 40 settings at each fixed p. Do not assume monotonicity, interpolate, optimize after observing a trial, or claim a continuous minimum. Separately compute natural-only power at 1,024 worlds for each setting.

## Locked predictions

Use the order U, W, R, V, T within each block, one claim per rule. All eight route and earlier assignment combinations must pass. Use full delivery at N = 512 unless specified.

| Claims | Quantity | Required result |
| --- | --- | --- |
| L662–L666 | Uniform offers at 10% | Power at least 80% |
| L667–L671 | Paired power advantage at 10% | Close first over strong first by at least 5 percentage points for U, W, R, T. Strong first over close first by at least 5 points for V |
| L672–L676 | Change from the same setting's natural power | At least −1 percentage point for **every** policy and every p from 1 to 100 with full delivery |
| L677–L681 | Uniform offers at 25%, half delivered | Power at least 80% |
| L682–L686 | Natural displays only at N = 1,024 | Power at least 80% |

Ten percent tests a modest extension of natural randomization. U changes sharply at zero. W gives less weight to extra votes at high margins. For R the probability of choosing the leading side can saturate. These considerations motivate trying close panels first. The opposite prediction for V reflects the increasing marginal contribution to pressure at large leads. A threshold can instead be most sensitive at an intermediate margin. Adding low-sensitivity histories may dilute the informative sample. The one-point guard tests practically consequential harm relative to natural displays. It allows declines between successive offer rates. Twenty-five percent at half delivery gives slightly more delivered assignments on average than 10% at full delivery. Undelivered offers can still contribute noise. These thresholds are design choices.

Use unrounded population values and an absolute numerical allowance of 1e-8 per rate or 2e-8 per difference. Reproduce if the least favorable value minus the allowance reaches the threshold. Refute if that value plus the allowance falls below the threshold. Otherwise retain stated. Use the conservative criterion for descriptive crossings too. Archive the worst setting and value for every claim. No trial estimate decides a claim.

## Checks and release

- Verify the integer conditional cutoffs through M = 1,024, including maximality. Check equal expected cost and both I2 endpoints to 1e-9. At every point require sham power at most 0.05 + 1e-8. The analytic sham sets conditional agreement to one half by construction. It checks aggregation only.
- Check the power calculation against independent Bernoulli convolution to 1e-9 at p = 0, 10, 25, 50, 100 for both delivery rates and all policies, and for doubled natural sampling. Include small direct enumerations and delivery and selection edge cases.
- Use fresh PCG64 draws with NumPy 2.5.5, Python 3.12 and SeedSequence root 97379. Index separately by stage and setting. For each setting simulate 32,768 complete histories through tick 78. Share them across policies. For p = 10 and 25, both delivery rates and all three policies, simulate final ballots and an independent-sign sham. In the sham use an independent fair target to drive the response, retaining eligibility, delivery and fallback. Compare offer, match and mismatch frequencies against integration, including sham matches and misses.
- For those same settings and policies simulate 16,384 independent trials of 512 worlds from the three integrated categories for actual and sham rejection rates. Also simulate 16,384 natural-only trials of 1,024 worlds per setting. These check aggregation. They share the integrated probabilities. No checks count as independent evidence for the predictions.
- Require every simulated frequency within 0.025 of its population value. With fewer than 5,000 comparisons, the two-sided Hoeffding union bound at 16,384 repetitions is below 0.00002. Disclose and investigate failures without changing the seed or predictions. Archive integer counts, stream mapping, curves, decisions and reproducible CI commands.

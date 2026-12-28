# I7 · Who Checks the Checkers? · Preregistration

[Milestone 41](https://github.com/weklund/mimetic-lab/milestone/41) · [Identification #68](https://github.com/weklund/mimetic-lab/issues/68) · [Base after #100](https://github.com/weklund/mimetic-lab/tree/05c3e4abae0d96093ee588f32f9f95e6f3b25dad) · [L752–L773](../../claims/claims.yaml)

[I6](i6.md) proved that repeating one record can preserve ambiguity indefinitely. A separate reading of the cue at a common error rate below one half separates the two rules. Here neither measurement is privileged. Each explanation may fit **its own two unknown error rates**. Does linking the measurements to the same decision matter?

**Known before the run.** The moment argument and candidate witnesses below are algebraic deductions from I6. The clean cue–vote moments have already been checked by hand and in exact arithmetic. L752–L755 formalize or check deductions. The finite results L756–L773 have not been evaluated. Publish this design and the statements before proof or code. Publish the implementation before drawing the registered samples. Keep all outcomes.

## Data and observation

Use the [I6 static law](i6-design.md). In each independent group a fair binary state generates a private cue X accurate with probability 2/3 and, independently given the state, a display D. One ballot Y follows. One arm and one rule hold across a trial.

* B compares learning L with selective copying GL. The unpaid display is correct with probability 3/4. GL copies with probability 8/17.
* C compares strategic coordination S with selective copying GS. Matching the fair coin display pays. GS copies with probability 16/35.
* Each primary rule matches D with probability 6/7 when X = D and 3/5 otherwise. A noncopier draw under GL or GS follows X with probability 2/3. Each pair has identical public (D,Y) probabilities. B is a control because its report–display agreement already carries reliability information.

Each of 4,096 groups can supply an ordinary report Z and a verification A. Both measure **X**, with symmetric flip probabilities u and v. Assign z reports and a checks to predetermined groups with p linked pairs. There are p pairs, z−p report-only groups and a−p check-only groups. Unmeasured groups supply no likelihood ratio. Observations are D,Y and the assigned measurements. No response to measurement, outcome selection or updates. Costs are z + 4a as in I6. Overlap changes the number of distinct measured groups.

With probability r the two errors use a common uniform draw compared to u and v, otherwise they use independent draws. Thus P(both wrong) = (1−r)uv + r min(u,v). The other cells follow from the unchanged margins. The draw is independent of the cue, state, display and vote. Use fresh randomness across groups. At r = 1 the two measurements coincide only when their rates are equal. The mixing probability r need not equal an error correlation.

## 1. Can two fallible measurements identify the rule?

Encode signs as ±1. Write M(U,V) = P(U = V) − P(U ≠ V). In C let c = M(X,Y), equal to 27/105 under S and 19/105 under GS.

* **L752.** Derive from the C law in Lean, at r = 0, M(Y,Z) = c(1−2u), M(Y,A) = c(1−2v), M(Z,A) = (1−2u)(1−2v). Hence the first two moments multiply to c² times the third.
* **L753.** Prove injectivity in Lean. For both rates in [0,1/2) equality of paired laws implies equality of the rule and both rates, even when the competing account can choose its own rates. Positive mass for a representative paired stratum suffices in population. This says nothing about precision with few pairs.
* **L754.** Prove the counterexamples in Lean. Write t = 59/270, q = 5888/12449. With no pairing, S at u = v = t and GS at u = v = 1/10 have identical single-measurement laws. With pairing, S at t,t and r = q matches GS at 1/10,1/10 and r = 0 on the entire observable law. Thus unknown partial dependence can erase the distinction. Guard the proofs against new axioms.
* **L755.** Use exact fractions for every rule and fitting-grid triple below. Check normalization, the two single margins, the independent C moments, both counterexamples and separation for the independent linked witness. Check that at u = v and r = 1 a pair duplicates a single report. Enumerate full signed cells before collapsing them. A failed identity fails this check.

## Analysis fixed before sampling

Use equal priors on the two rules. Independently put uniform priors on u and v over H = (1/20, 1/10, 1/5, t, 3/10). The **independent** analyst fixes r = 0. The **flexible** analyst puts uniform prior on R = (0, 1/4, q, 3/4, 1). Neither sees the generating parameters. Multiply group likelihoods across all measured strata before averaging over these global parameters. Use symmetric cells ordered by the measured signs agreeing with D, Z before A, then Y agreeing with D, false before true. Omit missing bits. Zero-probability cells with zero observations contribute a factor of one. Use float64 log sums with tolerance 1e−9 in log odds at each cutoff.

Split forced ties equally. Balanced accuracy averages the two truth-specific correct forced fractions. A confident decision requires odds of at least 19 to 1. Coverage means the probability of issuing a confident decision. Count wrong calls both per trial and per issued decision, leaving the latter undefined at zero coverage. A false copier rate counts confident copier calls over **all** primary trials. Every analyst sees the same draws.

**Joint target.** Require balanced accuracy ≥ 80%, and under **each** truth coverage ≥ 50% and error among calls ≤ 10%. Score the last condition as 0.10 × coverage − wrong calls per trial ≥ 0. This avoids treating a noisy ratio as an unconditional rate. Zero calls cannot pass coverage. Report the first tested passing value and every qualifying value. Do not interpolate or assume monotonicity.

## 2. Does pairing beat breadth at equal cost?

At (z,a) = (256,64) and (1024,256), vary p over 0, a/4, a/2, a in that order. For each plan run (u,v) = (1/5,1/10), (t,t), (1/10,1/10) at r = 0. Compare full overlap to disjoint sampling. Also combine the **primary** rows at t,t with the **copier** rows at 1/10,1/10. Call this the matched comparison. In C the disjoint laws coincide, so any fixed analyst has exactly 50% balanced accuracy in population. Use separate streams for the two sides. Report ordinary common-rate and matched comparisons separately.

## 3. How many checks support reliable decisions?

At r = 0 run both (1/5,1/10) and (1/5,1/5). First hold z = 2,048 fixed and set p = a = 0, 32, 128, 512, 1,024, 2,048. Then set z = a = p to 128, 256, 512, 1,024, 2,048, 4,096. These are different budget paths. Evaluate the joint target for both analysts, arms and rate pairs, using the first tested success in each path. Report all components even if the target fails.

## 4. What happens if the check shares mistakes?

With z = a = p = 2,048 vary r over R at each rate pair in question 2. Compare independent and flexible fitting. Record the first tested r with an independent false copier rate of at least 10% and all such r. Show the matched C comparison as S at t,t across r versus fixed GS at 1/10,1/10 and r = 0. Its accuracy must be 50% in population at q. No general monotone dependence threshold is assumed.

### Finite predictions

Each paired ID gives one claim for B followed by one for C. Unless specified use the independent analyst. Differences are signed. A point is one percentage point. The three-point design threshold and the 80% accuracy target follow I6. The coverage floor excludes near-universal abstention. The ten percent ceiling follows I5.

| Claim | Prediction |
| --- | --- |
| L756–L757 | Q2, (256,64), rates 1/5,1/10. Full overlap beats disjoint accuracy by ≥ 3 points. |
| L758–L759 | Q2, (1024,256), rates 1/5,1/10. Full overlap beats disjoint accuracy by ≥ 3 points. |
| L760–L761 | Q2, (1024,256), matched comparison. Full overlap beats disjoint accuracy by ≥ 10 points. |
| L762–L763 | Q3, rates 1/5,1/10. At 2,048 reports with 512 linked checks the joint target passes. |
| L764–L765 | Q3, rates 1/5,1/10. At 2,048 fully paired groups the joint target passes. |
| L766–L767 | Q3, both rates 1/5. At 4,096 fully paired groups the joint target passes. |
| L768–L769 | Q4, both rates t. From r = 0 to q the false copier rate rises by ≥ 15 points. |
| L770–L771 | Q4, both rates t and r = q. Flexible fitting lowers the false copier rate by ≥ 15 points. |
| L772 | Q4, C, both rates t and r = q. Flexible fitting abstains on ≥ 90% of S trials. |
| L773 | Q4, C, both rates t and r = 1/4. Independent fitting reaches ≥ 80% balanced accuracy. |

## Inference, replication and release

Use Python 3.12 and the [pinned packages](../e2/requirements.txt). For each arm, plan and truth draw 32,768 independent trials. Order plans by questions 2, 3, 4. For Q2 nest budget, overlap, rates. For Q3 nest rates, path, size. For Q4 nest rates then r. Keep the first instance of any duplicate. Seed PCG64 with [107041, arm, design, side], indexed from zero, B before C and primary before copier. Sample categorical outcomes with uniform integers over the exact common denominator of rational cells, accumulating counts per trial. Draw strata in paired, report-only, check-only order, skipping empty strata. Freeze implementation before the first draw. Archive integer counts, code, exact checks, threshold crossings, all verdicts and a byte replay on macOS ARM64 and Linux x86-64. Investigate any divergence.

Use a simultaneous Hoeffding radius of 0.016 on each trial mean with range width at most one. This includes half credit and the conditional-error margin (values −0.9, 0, 0.1). Average or take minima using component bounds. Differences use 0.032. Fewer than 10,000 two-sided bounds give family error below 1% by union bound. This covers simulation error under the fitted design only. Reproduce a prediction if every lower bound reaches its threshold, refute if any upper bound is strictly below and otherwise keep it stated. Report unrounded decisions. No top-ups or changes to thresholds.

Independently simulate 65,536 groups from state, cue, display, decision and error draws for each rule at (u,v,r) = (1/5,1/10,0), (t,t,q), (1/5,1/10,1), (1/10,1/10,0). Seed [107042, arm, case, side]. Require all paired cell frequencies within 0.015 of the exact law. Cross-check small joint likelihoods by exact arithmetic and verify the map against archived decisions. Failure of verification leaves affected claims open pending investigation. This concerns synthetic rules and cannot establish an individual's motive or test G4.

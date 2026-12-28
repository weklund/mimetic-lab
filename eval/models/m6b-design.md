# M6b · Who Speaks, Who Gets Named, and Why?

[Milestone 43](https://github.com/weklund/mimetic-lab/milestone/43) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Base after PR #102](https://github.com/weklund/mimetic-lab/tree/3c233990758f5bb582822fb00f860452ae0cf7fb) · [Claim map](../../claims/claims.yaml)

**Synthetic preregistration.** Publish this plan and L789–L813 before implementation, then publish the code before drawing any registered samples. Keep all outcomes. These are tests of invented response laws, analysis methods and the limits of the proposed experiment. L774 remains an untested human prediction. There is no panel, recruitment, message delivery, participant data, language model respondent or empirical test. No G claim can change. Neither the case nor any proposed information or incentive manipulation is approved for human use.

[M6a](m6a.md) established two planning hazards. Bounds on a ten-point interaction included zero under 5% independent loss in the population. A positive interaction also arose from less private naming or fewer visible abstentions. [C2](c2.md) and [I4](i4.md) gave examples of different response rules producing the same observations. The questions below ask which distinctions survive in the proposed audience task. M6a informed the grid and hypotheses. Its effect sizes are planning inputs.

## Common record

Use M6a’s fixed fictional case and balanced assigned target, including when hidden. PH, PS, VH and VS cross a private or peer-visible answer with a hidden or shown earlier nomination. Each synthetic observer casts one ballot. Write T for naming the assigned target, O for the alternative and B for explicitly declining to name either. A missing answer supplies none of those judgments. All percentages of missingness refer to expected rates. For any four shares x, let **D(x) = x_VS − x_VH − x_PS + x_PH**. Use the signed weights (+1, −1, −1, +1) in PH, PS, VH, VS order. All effects below are fractions unless marked as points.

For Q1 and Q2 retain K = 16 observers per earlier reader, one reader per target per block, 32 assigned observers per independent block and eight per arm. Use M6a’s allocation slots. No ID or order effect. The two target identities and option orders are equally represented. Collapse exchangeable slots where appropriate. Use M6a’s block Student intervals with sample variance, blocks minus one degrees of freedom, strict signs, clipping to the possible range and the full range for a zero variance endpoint. A direction is positive if the lower bound exceeds zero. Negative requires the upper bound below zero. Use a fresh stream in each experiment series.

## Q1 · How much does it matter who skips?

At the same expected loss in **each** arm, vary which judgments are missing. Run these five profiles in order.

| Profile | N | Complete target rates in arm order |
| --- | ---: | --- |
| independent | 3,200 | 35,35,35,45% |
| independent | 4,800 | same |
| independent | 6,880 | same |
| varying | 4,800 | same means with the M6a block shocks |
| null | 4,800 | 35,35,35,35% |

In the varying profile add ±2 points for target A/B respectively, a common fair ±3 per block, a fair ±2 per reader and a fair ±15 in VS for the block. Draw those three random sign arrays independently in that order. The full target probability p is conditional on this slot. Q1 uses the binary margin T against O or B. The complete ballot law could split the remainder into 30% B and the rest O as in M6a. No Q1 analysis conditions on substantive naming.

Start with a complete control per profile. Cross loss rates **0.5%, 1%, 2%, 3%, 4% and 5%** with these five patterns in the listed order. Let m be the joint probability of a target answer and a skip. Use m = r p in every unmodified arm at skip rate r. Where indicated, m = r(p/4 + 3b/4) with b = 1 for disproportionate loss of target answers and b = 0 for disproportionate loss of other answers. The 75% tilt is a stress assumption. The hidden arms use independent loss.

| Pattern | PS | VS | Possible interpretation |
| --- | --- | --- | --- |
| random | unchanged | unchanged | Independent nonresponse |
| shy_match | unchanged | b = 1 | Reluctance to appear to follow |
| shy_other | unchanged | b = 0 | Reluctance to withhold agreement |
| inflate | b = 1 | b = 0 | Opposite pressures enlarge the apparent gap |
| attenuate | b = 0 | b = 1 | Opposite pressures shrink the apparent gap |

This fixes the marginal skip probability, including within shock strata. It does not force the realized number of skips. Each seat uses the same integer U in [0,80000) for all patterns and rates within a trial. The latent target is U < 80000p. A missing target has U < 80000m. A missing non-target has 80000p ≤ U < 80000(p + r − m). All endpoints are integers. This pairs comparisons and keeps the complete ballots fixed across loss patterns. Within each trial, slot order is block, reader A then B, arm, four observers. Generate Q2 in the same slot order. Draw U after any signs.

**Estimators.** Retain the assignment denominator. Use the minimum and maximum completions of M6a and their conservative 95% envelope. Also report M6a's intentionally naive pooled normal comparison on available answers. Record both directions, envelope coverage of the true full-data D(T), naive positive and negative rates and undefined naive calls over all trials. Save total missing and retained target counts per arm. The complete row supplies the no-loss benchmark.

**Independent arithmetic.** Average slot laws over the balanced signs. Exact population bounds are D(p − m) ± 2r and the available-case limit is D(p − m)/(1 − r). Derive the zero crossing by pattern. Check by enumeration of the missing allocations. Also construct a pair of complete laws with opposite effects and the same visible distribution. Each arm shows (T,O,B,missing) = (32.5,32.5,30,5)%. Split the hidden misses evenly. In shown arms assign all misses to T in one arm and O in the other, then reverse. The full laws are unrestricted completions outside the five stress patterns.

## Q2 · Does the audience change who gets named or whether anyone is named?

Use complete synthetic ballots at N = 3,200, 4,800, 6,880 and 12,800. Cells below give (T,O,B) in percent. PH and VH always use (35,35,30). Other than the specified changes, all slots are independent. Draw uniform integers in [0,1000) and lay out T then O then B.

| Case | PS | VS | Change imposed |
| --- | --- | --- | --- |
| flat | 35,35,30 | 35,35,30 | No change |
| identity | 35,35,30 | 45,25,30 | Reallocation between names |
| willingness | 35,35,30 | 45,45,10 | More naming, equal split |
| mixed | 35,35,30 | 45,35,20 | Both margins change |
| salience | 45.5,24.5,30 | 58.5,31.5,10 | Same disclosed target share among namers, different naming rates |
| private_drop | 25,45,30 | 35,35,30 | Falling confidential agreement only |

Use A = T + O (any naming), S = T − O (net target support) and q = T/A (target fraction among namers). Always report D(T), D(A), D(S), D(q) and both components of D(T). Verify 2D(T) = D(A) + D(S). D(q) compares different sets of people and can reflect changing composition. No switch or direct effect among a fixed group of namers is identified. Demonstrate this by giving two joint tables for VH and VS in the identity case with the same observed margins and different O-to-T switch rates. Enumerate the sharp minimum and maximum such rates in counts per 100.

Use 95% intervals for D(T), its two components and D(S). The two diagnostic margins D(A) and D(q) each use **97.5%** two-sided intervals for positive and negative calls (Bonferroni across the two). Also test each separately for equivalence with its 90% interval strictly inside ±5 points. These diagnostics have no standing as human endpoints. For q, pool arm counts before division. Use a linearized standard error. In each block sum w_j (T_bj − q_j A_bj)/mean_b(A_bj) over arms, where T_bj and A_bj are counts. Use the sample SD of that sum divided by the square root of the number of blocks, centered for inference at D(q). Use [−1,1] for a single T component, [−4,4] for D(S) and [−2,2] for the other interactions as clipping limits. An undefined ratio gets the full interval and no ratio call. A zero standard error gives no call and the full possible interval for that measure. Keep all trials in rate denominators.

Record positive and negative calls, primary interval coverage by measure, equivalence by margin, both margins positive, each positive with the other equivalent, either diagnostic interval excluding zero, and a positive D(T) with unresolved visible component. Archive arm compositions. D(q) is a descriptive ratio. A positive D(S) alone can arise when the split among namers responds equally to disclosure under both audience promises.

## Q3 · Which motives can look identical?

These are synthetic restrictions, chosen to make identification hard. Each person names someone with probability 7/10. Conditional on naming, the unaided choice is fair. An active rule raises the chance of following the displayed choice to 9/14. Thus a positive response has (T,O,B) = (45,25,30)% and an inactive one (35,35,30)%. A reversed response interchanges the two names. The fitted models share the same original M6a law. The private and hidden arms are inactive. The original VS activates each model. The analyst imposes this common calibration. It supplies no evidence about psychological response rates.

* **M, adopted hostility.** When a nomination is shown with an audience promised, a fraction 2/7 of those naming adopt the target and retain that inclination through every probe. This specifies a single-step adoption rule, far short of community polarization.
* **E, anticipated evaluation.** A reviewer who will see both answers makes agreement worth odds 9 to 5. Canceling access removes this concern.
* **P, politeness.** If the original reader will personally receive the answer, redirect a fraction 2/7 of would-be alternative names toward that reader's nomination.
* **L, informational learning with audience-dependent attention.** The original promise induces attention to a reader treated as correct with subjective probability 9/14. A symmetric signal with this accuracy and a fair prior gives the same posterior by probability matching. An explicit guess carries no information. The interpretation persists after cancellation. Pure audience-invariant learning is a separate negative control. It updates in PS too and predicts D(T) = 0. An objective informational advantage is not given in the workshop case.
* **C, strategic agreement.** A perceived goal to align yields odds 9 to 5 when the original reader sees the answer. Reversing that goal inverts the odds. There is no actual reward in M6a. This is a hypothetical subjective utility.
* **R, substitution.** Use E when active, otherwise use L if active. There is no adoption of hostility. Use only the first active rule, with no averaging.
* **F, focal label.** Attention makes a fraction 2/7 of namers repeat the focal label after initial public exposure, with no hostility. This alternative is always outside the fitted list.

Test four departures from VS, then one combination. These are hypothetical interventions on response rules. They are not proposed participant scripts. Handoff sends the choice to a third-party evaluator who knows the nomination. A guess removes the source's perceived informational value. Reversal makes disagreement the perceived coordination goal. Cancellation removes the audience after disclosure but before the ballot. Each independent observer sees one condition. The combination makes the reader a guesser and then cancels access.

| Rule | Original VS | Handoff | Guess | Reversal | Cancellation | Guess + cancellation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| M | +1 | +1 | +1 | +1 | +1 | +1 |
| E | +1 | +1 | +1 | +1 | 0 | 0 |
| P | +1 | 0 | +1 | +1 | 0 | 0 |
| L | +1 | +1 | 0 | +1 | +1 | 0 |
| C | +1 | 0 | +1 | −1 | 0 | 0 |
| R | +1 | +1 | +1 | +1 | +1 | 0 |
| F | +1 | +1 | +1 | +1 | +1 | +1 |

Derive the probability vectors from the rules. Check exact equivalence classes on all 32 subsets of the five departures and the original arms. Include the pure learning control in the original comparison only. The assumed exclusions carry the identification result. A real credibility change might alter courtesy too.

**Blinded recovery.** Compare equal budgets of 400, 1,600 and 4,800 independent diagnostic observers. Repeat 1,600 with each effect at half strength (independent 50% fallback to the unaided ballot). The analyst always uses full-strength templates. There are no order constraints, fitted nuisance parameters or new cues in the inference step. Each design spends the whole budget on one of three panels. Original uses VS only since PH, PS and VH are identical under every fitted model. Singles splits equally across the four single departures. Joint splits equally across those four and the combination. This is a design comparison for new observations, with no training sample. Use all seven generating rules in table order. Draw integers in [0,100) in trial, probe, observer order with T first, then O and B. Compute the categorical likelihood given counts per probe. Give each fitted template equal prior weight. The classifier receives only counts, panel and list. It calls the most probable model only at posterior probability ≥95%. A tie cannot pass. Otherwise abstain. When a numerical threshold is within 10⁻¹⁰ of 0.95, use an exact integer likelihood comparison.

Fit M,E,P,L,C on Original and Singles. Fit M,E,P,L,C,R on the same Singles records and on Joint. Archive the complete call table including abstention and off-list errors. Any call when the generator is outside the list is wrong about the named rule, even when the ballot law matches. Recovery requires the minimum correct rate across all in-list rules ≥80% and maximum wrong rate ≤5%, both unconditional. Equal priors and calibrated odds are deliberately favorable. Report confident M calls for R and F separately. Those rates concern the stipulated analyst and candidate lists.

## Frozen run and decisions

Use Python 3.12 with the [pinned stack](../e2/requirements.txt). Independent PCG64 streams from NumPy SeedSequence [106620, question number, zero-based series index]. Use 16,384 repetitions in batches of 128. Q1 indexes the five profile rows. Q2 indexes case then N (N varies fastest). Q3 indexes panel (Original, Singles, Joint), budget (400, 1600, 4800, half-strength 1600), then generating rule (fastest). Use signed 16-bit integer 0/1 draws mapped to −1/+1 for shocks, unsigned 32-bit draws in Q1, unsigned 16-bit in Q2 and unsigned 8-bit in Q3. No other registered draws. Slot labels and responses are fictional. No applications or data from people enter a stream.

There are 5 + 24 + 84 = 113 independent series. Each Q1 series supplies a complete arm comparison and 30 paired loss comparisons. Each Q3 Singles dataset is scored twice. Report unique experiments separately from repeated analyses. Keep integer event totals, per-event rates and plug-in Monte Carlo standard errors √(p(1−p)/16384). Use a simultaneous allowance of ±0.022 on each event probability, ±0.044 for a difference. Fewer than 10,000 event means give a union bound of 2 × 10,000 × exp(−2 × 16,384 × 0.022²) below 1%. Independence across different events is unnecessary. Compare unrounded rates. Reproduce when the conservative bound meets the threshold, refute when the opposite bound strictly misses, otherwise leave stated. A conjunction requires every part. One clear failure refutes it. Exact checks require agreement on every named item. A failed invariant must be investigated and disclosed. Do not change the decision rules after the run.

### Exact checks

* L789. All 155 Q1 rows agree with completion enumeration and the available-case formula. The equal-record 5% witness admits full interactions of both +5 and −5 points.
* L790. All six Q2 laws satisfy the signed decomposition. The identity margins admit both zero and ten O-to-T changes per 100, with sharp range zero through 35.
* L791. All seven gated Q3 rules match on the entire original ballot law with D(T) = 10 points. Ungated learning gives zero. F and M agree on every probe.
* L792. Among the five departures, the four singles are a smallest separating set for the five primary rules. All five departures are required when adding R.

### Q1 · Loss

* L793. The minimum bounded coverage over all profiles and patterns is at least 92% and maximum bounded positive rate on null rows is at most 6%.
* L794. At 4,800 independent observers with 0.5% loss every pattern retains at least 80% bounded positive power.
* L795. At 3,200 independent observers with 1% random loss bounded positive power is at least 70%.
* L796. Under varying effects with 4,800 observers and 1% loss every pattern retains at least 80% bounded positive power.
* L797. At 6,880 independent observers with 2% random loss bounded positive power is at least 80%.
* L798. At 4,800 independent observers with 3% loss the bounded positive rate under inflate exceeds the rate under attenuate by at least 40 points.
* L799. At 4% loss under inflate the naive positive rate under the null is at least 20%.
* L800. At 4,800 independent observers with 5% loss bounded positive power is at most 10% for every pattern.

### Q2 · Target and naming

* L801. In flat at all four sizes the probability that either diagnostic interval excludes zero is at most 8%.
* L802. At 4,800 the positive q call rate for identity and positive A call rate for willingness both reach at least 80%.
* L803. At 6,880 both pure cases achieve at least 80% positive calls on the changing margin jointly with equivalence on the other.
* L804. At 12,800 the mixed case yields both positive margin calls at least 80% of the time.
* L805. At 12,800 salience yields positive D(S) at least 40% of the time and positive D(q) at most 5% of the time.
* L806. At 4,800 private_drop gives positive D(T) with unresolved visible disclosure at least 80% of the time.

### Q3 · Rival accounts

* L807. At 400 full-strength observations Singles recovers the five primary rules under the joint 80% correct and 5% wrong requirements.
* L808. At 1,600 full-strength observations Singles recovers the five primary rules under both requirements.
* L809. At 1,600 full-strength observations Joint recovers the expanded six-rule list under both requirements.
* L810. At 4,800 full-strength observations Joint recovers the expanded six-rule list under both requirements.
* L811. At 1,600 full-strength observations with R generating, Singles calls M at least 80% of the time under five candidates and abstains at least 95% of the time under six.
* L812. At 1,600 half-strength observations Joint recovers the expanded six-rule list under both requirements.
* L813. At 4,800 full-strength observations Joint confidently calls M on at least 90% of F trials.

Only L789 through L813 are scored. These measurements do not select an M6 study or establish a motive in people.

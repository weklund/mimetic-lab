# C3k · The Fragility of Consensus · Preregistration

[Milestone 29](https://github.com/weklund/mimetic-lab/milestone/29) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/e60a78701bda722670b4078817f4a7d47cb5e572)

In [C3j](c3j.md) under opposing directions and convex response, 70.35% of primary worlds in the matched comparison reached unanimity. Only 14.05% were unanimous at tick 120. That snapshot cannot tell us how long the first spell lasted or whether a later spell named the same person. We know C3j, including its exploratory results. Publish this design and L296 through L320 before C3k implementation, simulation or numerical evaluation. Use only fresh worlds.

## Four questions

1. How long does the first unanimous agreement last?
2. Is a lone first dissenter more likely to come from the group whose evidence conflicts with the first target? Separate leaving the consensus from actively naming the other target.
3. After the first break, how often do all twelve agree again?
4. When they first return, is the target the same?

## Population and clock

Keep the [C3j process](c3j-design.md), including the five pressure rules U, W, R, V and T and two simultaneous ballots per tick. Each group has six voters. Replace the oldest position in each group. Each voter reads four prior posts at ages 1, 2, 4 and 5, including blanks. Use three routes. Local 0000 keeps all posts within the group. Connected 1100 takes the newest two from the other group and 0011 the oldest two. These are the two routes averaged in C3j. Here each must pass on its own. The local route is a descriptive control.

Keep one fair sign per group for the entire run. The signs are equal under shared evidence, independent under independent evidence, and opposite under opposing evidence. Each new private sign matches its own group direction with probability 2/3. Draws of correctness are independent across voters and ticks. A conflicting group means the one whose **latent direction** favors the other target. An individual private sign can disagree with that direction. No direction represents objective truth.

The primary opening is eleven blanks then Alex in B. Split randomly permutes five Alex, five Casey and two blanks. In the opposed start all A voters name Alex and all B voters Casey. Dates run from −5 through 0, A then B at each date. The opposed start is separate from the opposing signal law. Use 32,768 independent paired worlds per opening.

## Three observation windows

Always run 240 ticks. Evaluate after both ballots commit. Opening positions do not count as outcomes. A hit requires twelve identical **nonblank** votes. No joining across separated spells.

- **Entry.** Find the first hit H in ticks 1 through 120 inclusive. Later first hits cannot enter. Record first target C. All duration probabilities condition on entry. Report the entry count over all worlds.
- **First break.** Inspect H+1 through H+60 inclusive. D is the first offset at which either updating voter departs from C. D = 1 means only the entry tick was unanimous. If no break occurs, report D > 60, right-censored. Report survival P(D > d | entry) for d = 0 through 60, the first d with survival at most one half (or >60) and the restricted mean E[min(D,60)] from survival at d = 0 through 59. D > 6 requires the entry tick and six further unanimous ticks.
- **First return.** For breaks at offset D ≤ 60, inspect ticks H+D+1 through H+D+60 inclusive for the first hit on either side. Record the offset and target. Censor a longer wait at 60. At each lag report cumulative returns to C and to the other target over **all observed first breaks**. Also report same-target share among observed returns. The next tick after a break cannot already restore unanimity because a changed vote remains on the roster for six ticks. Check this invariant. A broken spell does not reset the original clock.

Follow-up extends beyond tick 120 even for late entrants. The last eligible return is at tick 240. A miss, an unbroken spell, a break without observed return and a switch on return are different outcomes. No extrapolation past either 60-tick window.

## Identifying a dissenter

At the first break record both new ballots relative to C. Distinguish retention, abstention and naming the alternative. A **solo departure** requires exactly one departure and the other voter retaining C. A **solo reversal** further requires the departing voter to name the opposite target. Compare conflicting and aligned groups separately for those two denominators under opposing evidence. If both leave at the same tick, count a joint break and give neither priority. Include joint breaks in return statistics. Report the distribution of the two ballots and first returns broken down by solo abstention, solo reversal and joint break. Blank votes can end unanimity without supplying a new accusation.

## Decisions fixed before sampling

Score **opposing evidence only**. Require both primary and split and both connected routes separately. These four cells per prediction keep all route comparisons within the independent-world sampling unit. Do not pool routes as independent observations. The other environments, local control, opposed start, duration curves, event subtypes and numerical checks are descriptive. Within each row assign IDs in U, W, R, V, T order.

| IDs | Label | Conditional prediction |
| --- | --- | --- |
| L296 to L300 | Survival | At least 50% of entrants stay unanimous for six further ticks |
| L301 to L305 | Departure | At least 55% of solo departures come from the conflicting group |
| L306 to L310 | Reversal | At least 55% of solo reversals come from the conflicting group |
| L311 to L315 | Return | At least 50% of observed first breaks return within 60 ticks |
| L316 to L320 | Same | At least 55% of observed first returns name C |

The first and fourth rows ask whether the outcome is typical. The other three require five points above an equal split. An equal split is a benchmark. It is not a prediction of what the process would do without social pressure. Breaks, reversals and returns can be rare. Publish the numerator and denominator for every interval.

Use two-sided equal-tailed Clopper–Pearson binomial intervals with Bonferroni coverage of at least 95% over **100** estimates (25 claims × four cells). Each tail has probability 0.05 / 200. Within one cell each independent world contributes at most one eligible observation per endpoint. Conditional on its eligible count the success count is binomial. Dependence across tests does not invalidate the union bound. For zero eligible worlds use [0,1] and no point estimate. Invert the exact binomial tails numerically. Use unrounded limits for decisions.

Reproduce if all four lower bounds reach the row minimum. Refute if any upper bound is strictly below it. Otherwise leave stated. Check binary support and achievable precision at full eligibility before trials. No sample extensions, replacements of rare outcomes or changes to the thresholds. A failed minimum can coexist with a smaller effect. Results are conditional on different selected histories across response rules.

## Separate model calculation

While unanimous, every panel shows four copies of C. For given directions and C, let p and q be the probabilities that each of the two updating voters retains C, averaging over private signs and the ballot draw. Survival for d further ticks is (pq)^d. The one-tick probabilities of A alone leaving, B alone leaving and both leaving are (1−p)q, p(1−q) and (1−p)(1−q). For solo reversal replace the relevant departure probability by the probability of naming the alternative. Use these as analytic checks for opposing evidence. Swapping group labels and reversing target signs preserves the law, so one canonical orientation suffices.

Also compute a deterministic finite-state benchmark for opposing evidence. Begin with six identical pairs, condition on a break and propagate the distribution of the six most recent pairs using the same voting probabilities. At each step remove and count all mass returning to the first target or reaching the opposite one. Stop after 60 steps. Check mass conservation and the earliest possible return. This calculation in floating-point arithmetic checks the model without drawing worlds. It does not score claims or replace an unresolved interval. Compare the five benchmark probabilities with the sampled intervals and report any discrepancies.

## Reproduction

Use Python 3.12 and the [pinned dependencies](../e2/requirements.txt). Use row-major float64 PCG64 uniforms from SeedSequence([86296, opening, stream]). Openings 0, 1, 2 are primary, split and opposed. Stream 0 draws 482 columns per world. The first two yield independent A and B signs, positive below .5. Group A always uses A. Group B uses A, B or −A respectively in shared, independent and opposing. The remaining columns mark private matches below 2/3 in tick order, A then B. Use a stable argsort of twelve stream 1 uniforms per split row to index five +1, five −1 and two zeros. Streams 2 through 6 supply 480 ballot uniforms per row in U, W, R, V, T order. Reuse inputs across routes and environments. Check the C3j mixture identity for every ballot.

Run 3 openings × 3 environments × 3 routes × 5 rules = **135 cells**, 4,423,680 histories and 2,123,366,400 ballots. Archive opening and direction records, per-world events, curves, cell counts, full ballot hashes, simultaneous intervals, decisions and numerical checks. Replay all cells. Independently reconstruct ballots from voter identities and scalar cutoffs, track events as the roster changes, verify the clocks, check the interval inversion and test corrupted records. Report departures from the design.

These are synthetic votes on two external targets. A blank is observable. Its motivation is unknown. Agreement does not establish truth, human behavior, victim selection or peace after expulsion. The model has no reciprocal escalation of desire. G4 and #66 stay open.

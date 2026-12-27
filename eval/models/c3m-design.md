# C3m · The Persistence of Dissent · Preregistration

[Milestone 31](https://github.com/weklund/mimetic-lab/milestone/31) · [Priority 2](https://github.com/weklund/mimetic-lab/issues/66) · [Starting commit on PR #88](https://github.com/weklund/mimetic-lab/tree/2bdce232cf44c318a9164d1b9ba7a6efc4381d94)

[C3l](c3l.md) assigned a public departure from unanimity. Under convex response, changing a blank to a reversal produced a much larger difference in having **ever** regained unanimity than in **current** unanimity by tick 60. Its exploratory analyses and transition model are known. We use fresh worlds and will publish the design and statements for L362 through L416 before implementing the experiment or running any C3m trials.

## Four questions

1. **Duration.** How quickly does the effect of one reversal relative to abstention fade? Measure current agreement repeatedly. Separate an early disruption from a small late effect.
2. **Repetition.** Do four interventions by the same voter have a larger effect after release than one? Compare both a single opening intervention and a single intervention on the final scheduled turn. The second comparison controls recency.
3. **Coordination.** Do two voters exert more influence when their intermediate interventions occur together? Match identities, ballots, dose per person, marginal timing and both endpoints. Independence concerns the two intermediate choices. Both voters always start and finish together.
4. **Withdrawal.** Can a minority reduce later unanimity for the original target without a material increase in support for the alternative? Check both unanimous switches and ordinary votes. Also compare withdrawals with active reversals.

Here dissent is an externally assigned ballot. Z means a blank, R names the alternative and K names the original target. Later forced votes repeat an assigned action even when the voter would have made that choice freely or the crowd has changed sides. Thus the treatment fixes the number of assignments, not the number of actual changes. We do not model courage, innocence, defense of the accused, retaliation or motives. Neither the model nor these interventions establish a Girardian or human effect. G4 and #66 stay open.

## Process and schedules

Use the [C3l law](c3l-design.md#one-forced-pair) throughout. Twelve votes initially favor +1. Group A's evidence favors +1 and B's favors −1. Every tick one voter from each group replaces the oldest pair simultaneously using the previous roster. The private sign matches the group direction with probability 2/3 independently at each turn. Four visible posts have ages 1, 2, 4 and 5. A route bit of one takes the other group's vote and zero one's own. Score 1100 and 0011 separately. Include 0000 as a local diagnostic in the same interval family.

Multiply the panel sum by 7/4. Use U sign, W signed square root, R linear, V signed square and T signed indicator for absolute lead at least three, all odd and normalized to root mean square two on leads 1 to 4. The family R is distinct from a reversed ballot. Add pressure and the private sign to obtain y. Sample +1, −1 and blank in order using weights 2^(y/2), 2^(−y/2) and 2 with the first cumulative probability strictly above the draw.

At zero place the assigned pair in the newest two slots, with five older pairs of +1. A and B in the arm names identify the two voters who act at tick zero and again every six ticks. At ticks 1 through 120 draw both ordinary ballots even on forced turns. Replace **only** assigned ballots before committing the pair. The other voter cannot see a simultaneous intervention. In the simulation retain the new vote for all six ticks of its term, even when it was assigned. Never stop after a hit.

| Arms | Assignment |
| --- | --- |
| K | Both keep at zero. All later votes are free. |
| AZ, BZ, AR, BR | The named voter casts Z or R at zero. The other keeps. No later assignment. |
| LAZ, LBZ, LAR, LBR | Both keep at zero. Assign only the named voter at tick 30. |
| PAZ, PBZ, PAR, PBR | The named voter casts the specified ballot at zero, at one of 6 or 12, at one of 18 or 24, and at 30. The other keeps at zero and votes freely thereafter. |
| SZ, SR | Both cast the specified ballot at zero, on A's two intermediate dates and at 30. They share a schedule. |
| IZ, IR | Both cast the specified ballot at zero and at 30. Each uses their own independent intermediate dates. |

For each person choose independently and uniformly within each intermediate window. Reuse that person's schedule in every applicable arm, rule and route. An independent pair coincides twice with probability 1/4. Keep these worlds. The contrast estimates the effect of **assigning** shared timing relative to independent timing, including accidental coincidences. Any difference in the number of distinct calendar dates is part of this policy comparison.

## Observation windows

During a forced turn a blank prevents unanimity directly. Count outcomes only once every forced ballot for the comparison has been replaced. Ballots at tick 30 leave when the two actors update at tick 36. Tick 36 itself counts, since the outcome is measured after the free update. Earlier forces can affect this roster through subsequent choices. For a single opening assignment the analogous first free roster is at tick six.

Define division as the absence of twelve identical nonblank votes. It includes blank votes. E, P and L are per-world fractions of 12 ticks spent divided. O and M are indicators. S is a fraction of new votes.

| Field | Inclusive ticks | Outcome |
| --- | --- | --- |
| E | 6–17 | Early division, used only for opening assignments |
| P | 36–47 | Division in the first two complete cycles after release |
| L | 109–120 | Division in the final two cycles |
| O | 36–95 | Original target unanimous at least once |
| M | 36–95 | Alternative unanimous at least once |
| S | 36–95 | Share naming the alternative among 120 freely cast ballots |

O and M can both be true. Neither depends on which occurred first, including earlier hits. Always use all worlds. Publish both targets' current unanimity curves and new alternative vote counts at every tick, plus absolute rates for all arms. For duration show the R minus Z division gap for every complete 12-tick window starting at 6 through 109. Report the first start after which all remaining observed absolute gaps stay at or below five points. Use “none” if the final window fails. The last such window ends at 120. This descriptive time can change with the horizon. It has no formal simultaneous guarantee. Show the single-arm levels relative to K for context. For coordination report the realized distribution of zero, one or two coincident intermediate dates.

## Predictions and decisions

Each row assigns IDs in U, W, R, V, T order. Lower-case g ranges over A and B and x over Z and R. For paired withdrawals and reversals, h ranges over S and I. Require every listed variant on each connected route. All contrasts are first arm minus second arm in percentage points. A minimum is ≥5, equivalence is [−5,5] and a cap is ≤5. Five points retains C3l's materiality convention. A cap permits a decrease of any size.

| IDs | Question | Field | Contrast | Rule | Variants per route |
| --- | --- | --- | --- | --- | ---: |
| L362–366 | Impact | E | gR minus gZ | minimum | 2 |
| L367–371 | Fade | L | gR minus gZ | equivalence | 2 |
| L372–376 | RepeatZ | P | PgZ minus each of gZ and LgZ | minimum | 4 |
| L377–381 | RepeatR | P | PgR minus each of gR and LgR | minimum | 4 |
| L382–386 | Tail | L | Pgx minus Lgx | equivalence | 4 |
| L387–391 | TogetherZ | P | SZ minus IZ | minimum | 1 |
| L392–396 | TogetherR | P | SR minus IR | minimum | 1 |
| L397–401 | Withdraw | O | K minus hZ | minimum | 2 |
| L402–406 | Switch | M | hZ minus K | cap | 2 |
| L407–411 | Support | S | hZ minus K | cap | 2 |
| L412–416 | Redirect | M | hR minus hZ | minimum | 2 |

Conclude early disruption followed by fading only when Impact and Fade both reproduce for the same rule. Late equivalence on its own can reflect a small initial effect. A repeat claim requires a benefit over **both** controls. Interpret Tail separately. A failed five-point timing prediction does not establish equivalence. For context also report the mean division over ticks 6 to 29 for the paired arms. That period includes assigned votes and cannot establish persistence. For withdrawal without material redirection require Withdraw, Switch and Support all to reproduce for that rule. Any refutation defeats that conjunction, otherwise an unresolved component leaves it open. Redirect independently asks whether naming the alternative changes its prospects relative to abstaining. The five rules are separate models. V is the primary comparison because of C3l.

Before trial generation check support [−1,1] and full-sample precision. Each contrast averages 65,536 independent paired world differences. The unit is a world, never an update, voter or arm. With 26 variants × 3 routes × 5 rules = **390** simultaneous two-sided Hoeffding intervals, use Bonferroni family error .05. The common radius is √(2 log(15600) / 65536), about 1.717 points. Use unrounded bounds. Reproduce if every required interval is contained in the specified region. Refute if any required interval is disjoint from it. Leave stated otherwise. Include local contrasts in the correction and exclude them from verdicts. No rescoring from benchmarks or extensions of windows or sample sizes.

## Generation and checks

Use Python 3.12 and the [pinned dependencies](../e2/requirements.txt). Use NumPy PCG64 with SeedSequence([88362, stream]) and row-major float64 draws. Stream 0 supplies (65536, 240) private correctness uniforms, matching below 2/3. Streams 1 through 5 in UWRVT order supply equally shaped ballot draws. Within a tick use A then B. Stream 6 supplies (65536, 4) uniforms in A first window, A second, B first, B second order, choosing the earlier date below .5. Share future draws across all arms and routes within a rule. No random ballot at zero.

This gives 17 arms × 3 routes × 5 rules = **255 cells**, **16,711,680 histories** and **4,010,803,200 ballot slots after tick zero**, including overrides. Archive schedules, outcome counts by world, curves, hashes of actual ballots, paired estimates, simultaneous intervals and verdicts. Check every rule by replay and a separate reconstruction using voter identities, scalar cutoffs and independently decoded schedules. Check the assignment times, dose, paired controls, clock boundaries and accidental synchrony with fixtures. Verify that single and repeated paths agree up to the first later override and that independent and shared pairs coincide whenever both schedules match.

Calculate all scored and local expectations independently of the random draws by propagating probabilities on the last five pairs. Integrate over the scheduled dates, including coincidences. Handle the two ever-hit events separately and score tick 36 before dropping any hit mass. Use the previous C3k transition law. Report any numerical contrasts outside the archived intervals. Sharing the transition model limits this to a consistency check.

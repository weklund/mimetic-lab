# C3n · The Persistence of Target Identity · Preregistration

[Milestone 32](https://github.com/weklund/mimetic-lab/milestone/32) · [Priority 2](https://github.com/weklund/mimetic-lab/issues/66) · [C3m source revision](https://github.com/weklund/mimetic-lab/commit/b23e4643abb1c2cf587f057110f711ae888c1054)

C3m's [exploratory analysis](c3m.md#exploratory-analyses-of-target-identity) motivates this test. In the convex model, repeating a reversal shifted late unanimous time toward the alternative by about 1.5 percentage points while the difference in division was under 0.08 points. Both schedules still produced division on most ticks. We know those estimates. C3n uses fresh draws and doubles the observation horizon. We will publish this design and L417–L481 before implementing the study or generating any C3n outcomes.

## Questions

1. **Displacement.** After the forced votes expire, does the roster spend more time unanimous for the alternative and less for the original?
2. **Persistence.** Do both differences persist at the old horizon even when the time spent divided is similar? This is the primary question, with V specified in advance from C3m.
3. **Duration.** At twice the horizon, is the target shift still present or are all three differences small? Test both possibilities directly.
4. **Recurrence within a world.** Does the probability of seeing the alternative as the first unanimous target in **both** the early and late windows increase? Does the corresponding probability for the original fall? Aggregate time on each side does not identify this joint event.

These are model predictions about an assigned vote. The two targets are fixed labels. No person chooses to dissent, no victim is expelled and no agent remembers an identity outside the visible history. Agreement can break between windows. Repetition can change the probability of an early hit alone, so a difference in recurrence cannot establish a change in conditional loyalty. Neither a result about people nor a verdict on Girard follows. G4 and #66 remain open.

## Matched intervention

Reuse the [C3m process](c3m-design.md#process-and-schedules) with no change to the transition probabilities. Start twelve voters unanimous for the original (+1). A and B have independent private signs favoring +1 and −1 respectively with probability 2/3 at each turn. Each tick, one voter per group replaces the oldest pair simultaneously. Each sees four posts at ages 1, 2, 4 and 5. Route bit 1 takes the other group. Score 1100 and 0011 separately and report 0000 as a diagnostic.

Use the sign U, diminishing W, linear R, convex V and threshold T responses from C3m. Scale the visible sum by 7/4 before applying the calibrated response. Add the private sign to get y. Draw +1, −1 and blank (0) with weights 2^(y/2), 2^(−y/2) and 2 in that order, taking the first cumulative probability strictly above the draw. Draw both free choices even on an override turn. Replace only the named voter's ballot before either choice becomes visible. There is no stopping at unanimity.

Compare PAR with LAR for voter A and PBR with LBR for voter B. P assigns the alternative (−1) at zero, at one of 6 or 12, at one of 18 or 24 and at 30. Draw the two intermediate dates independently and uniformly by voter. L keeps the original at zero and assigns the alternative at 30 alone. The other member keeps the original at zero. All remaining ballots are free. A forced vote can equal the free vote. At tick 36 the last assigned ballot has left the roster. Each named voter acts every six ticks. The assignments share recency and differ in their earlier history. A and B at zero occupy the newest pair. The next replacement at tick one starts with the oldest pair.

## Measurements

Use every world, including those without agreement. Measure the **current** twelve votes after each tick. A roster unanimous for −1 counts toward A (alternative), unanimous for +1 toward O (original), and every other roster toward D (divided). In outcome names A means alternative. In arm names A is a voter. A window prefix L means late, while an arm prefix L means one assignment at tick 30.

| Window | Inclusive ticks | Use |
| --- | --- | --- |
| E | 36–47 | First two free cycles |
| L | 109–120 | C3m's final two cycles |
| X | 229–240 | Two cycles at the doubled horizon |

For each window, record the fraction of its 12 ticks in each state. Define **gain** as alternative time in P minus L, **loss** as original time in L minus P and **division** as divided time in P minus L. Thus gain − loss + division = 0. They describe a single partition and provide dependent evidence. Compare mean fractions across all worlds. Do not select on reaching unanimity.

Separately label each of E and L with its first unanimous target, or neither if none occurs. A unanimous roster at the window's first tick counts, including a run that began earlier. Later switches cannot change the label. Publish the complete 3 × 3 table in each arm. AA means alternative first in both windows, OO original first in both. Compare AA as P minus L, OO as L minus P. The denominator is always the original number of worlds, including for AA and OO. The two windows need not contain separate episodes. The label of a single first hit and a fraction of time are different measurements.

## Decisions

Each ID range follows U, W, R, V, T order. Each claim requires **both** connected routes and **both** voters separately. A minimum requires at least +1 percentage point. Equivalence requires the closed band [−1,+1] percentage points. Positive requires a strict increase above zero. We chose one point before new trials because C3m suggested target shifts around 1.5 points. Five points would miss the question. This finer threshold is a resolution for this study, with no claim of social importance. The rarer joint events test direction only.

| Claims | Field | Requirement |
| --- | --- | --- |
| L417–421 | E gain | Minimum |
| L422–426 | E loss | Minimum |
| L427–431 | E division | Equivalence |
| L432–436 | L gain | Minimum |
| L437–441 | L loss | Minimum |
| L442–446 | L division | Equivalence |
| L447–451 | X gain | Minimum |
| L452–456 | X loss | Minimum |
| L457–461 | X division | Equivalence |
| L462–466 | X gain | Equivalence |
| L467–471 | X loss | Equivalence |
| L472–476 | AA gain | Positive |
| L477–481 | OO loss | Positive |

For each rule require both early minima for displacement. Require displacement, both late minima and late division equivalence for **persistence with similar division**. For V these are L420, L425, L435, L440 and L445. Early division equivalence is a separate diagnostic. For extended persistence also require both X minima and X division equivalence. For convergence at X require all three X equivalences. Call it fading of a previously established effect only if persistence was established at L. Score recurrence separately using both positive tests. A conjunction reproduces if every component reproduces, is refuted if any component is refuted, and otherwise stays stated. A failed minimum alone cannot establish equivalence. Do not pool voters, routes or response rules.

## Sampling and uncertainty

Use 262,144 independent paired worlds in 16 blocks of 16,384. For zero-based block b and stream s use NumPy PCG64 with SeedSequence([89417, b, s]). Draw row-major float64 arrays. Stream 0 gives 480 private draws per world (tick order, A then B, below 2/3 matches the group). Streams 1 through 5 in UWRVT order give 480 ballot draws each. Stream 6 gives four calendar draws in A then B order, first then second window for each, below 1/2 choosing earlier. Share inputs across arms and routes within rule. Share private draws and schedules across rules. At zero there is no random ballot. There are 60 cells, 15,728,640 histories and 7,549,747,200 post-zero ballot slots including overrides.

Use simultaneous two-sided empirical Bernstein intervals for 11 distinct fields × 2 voters × 3 routes × 5 rules = **330** means. The two X equivalence tests per rule reuse the intervals for the same X minima. Include 0000 in the correction and exclude it from verdicts. The independent unit is a paired world difference d in [−1,1]. With sample variance s² (denominator n−1), m = 330, h = ln(4m/0.05), the radius in fractions is

    sqrt(2 s² h / n) + 14 h / (3 (n−1)).

Apply [Maurer and Pontil, Theorem 4](https://arxiv.org/pdf/0907.3740#page=2) to (1+d)/2 and (1−d)/2 with tail error 0.05/(2m), then rescale. Bonferroni needs no independence between contrasts. This accounts for small paired variance without choosing an interval method from the results. Before sampling check the support and the worst-case radius using s² ≤ n/(n−1), below 0.90 points. Intervals cover simulation sampling under the model assumptions.

Use unrounded limits. Reproduce if every required interval is contained in the prescribed region. Refute if any required interval is disjoint. Otherwise leave stated. For strict positivity an upper bound of zero refutes and a lower bound of zero is insufficient. No sample extensions, horizon changes, rescoring from benchmarks or claim substitution.

## Verification and release

Use Python 3.12 and the [pinned dependencies](../e2/requirements.txt). Publish the implementation and run timing, sign, support and decision fixtures before the full trials, then archive per-world records and dates, ballot hashes, tick counts, absolute levels, joint tables, differences, intervals and decisions. Replay all five rules. Independently reconstruct schedules and votes using voter identities and scalar cutoffs. Recompute partitions, margins, intervals and verdicts. Check that each world has exactly twelve ticks per window, the assigned voter leaves at tick 36 and changes to the clock or hit coding are detected.

For a numerical check propagate mass on five consecutive pairs, integrating over intervention dates and using the [C3k kernel](../c3k/benchmark.py). A unanimous roster requires five identical retained pairs and the matching new pair. Carry the first E label into L, and tally the first L label without counting subsequent hits twice. Check the full joint table, its margins and all contrasts. Use a 10^−11 absolute tolerance for numerical identities and replay. Compare archived discrete counts and hashes exactly. Compare the first two windows with the corresponding C3m numerical division rates. Publish discrepancies, including any intervals missed. The calculation shares transition assumptions. It cannot validate the model against human behavior.

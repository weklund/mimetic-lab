# C3o · The Memory of the Crowd · Preregistration

[Milestone 33](https://github.com/weklund/mimetic-lab/milestone/33) · [Priority 2](https://github.com/weklund/mimetic-lab/issues/66) · [C3n evidence](https://github.com/weklund/mimetic-lab/blob/fe17ee37a624cc1fcd5338d7f0021751146abca9/eval/models/c3n.md#exploratory-analyses-of-recurrence)

C3n found a late difference in *which* target reached unanimity when the two schedules produced similar time divided. Its exploratory split suggests that much of the joint recurrence difference comes from early establishment. Comparing only worlds with an early hit selects different populations. C3o instead changes the public record at the same time in **every** paired world, including worlds with no early agreement. C3n is known. Publish this design and L482 through L557 before implementing or running C3o.

## Four questions

1. **Sufficiency.** After matching the five newest pairs, can any older difference affect the future under common inputs? This is a structural question with a Lean proof and an exact replay control.
2. **Progressive matching.** How many recent pairs must we equalize to bring the late difference within one percentage point? Test both directions of transplant. Matching one more pair might increase or reverse an effect.
3. **Hidden position.** With identical current totals and identical posts visible for the next vote, can the placement of a pair outside that panel affect later ballots and unanimity?
4. **Duration.** How long does the hidden-position intervention affect which target wins? Check early and late target balance and late division separately.

Here “memory” means dependence of later public outcomes on earlier assignments through the state of the roster. The voting rule has no private memory of an intervention. Resetting public votes is an intervention on the model, with no requirement that the resulting hybrid roster arose naturally. No claim about human motives, cognition, Girard or victim selection follows. G4 and #66 remain open.

## Process and clock

Use [C3n's paired voting process](c3n-design.md#matched-intervention) and [C3m calendar](c3m-design.md#process-and-schedules) through tick 120. Begin with twelve votes for the original (+1). A reversal assigns −1, the alternative. A blank is 0. Group A's private direction favors +1 and B's favors −1. Sample each private sign independently, matching its direction with probability 2/3. At each tick the two oldest voters simultaneously replace their ballots from the preceding roster. A pair remains six ticks.

Each voter sees posts of ages 1, 2, 4 and 5. A route bit of one selects the other group, zero the same group. Multiply their sum by 7/4 before applying the C3m response calibrated to root mean square two at integer leads 1 through 4. Use sign U, signed square root W, linear R, signed square V and threshold T (absolute input at least three). Add the private sign to form y. Choose +1, −1 or blank in that order with weights 2^(y/2), 2^(−y/2) and 2, taking the first cumulative probability strictly above the draw. Score 1100 and 0011 separately. Keep 0000 in the interval correction for diagnosis alone.

Run two histories for the same named voter in each pair of worlds. P assigns a reversal at zero, at one of 6 or 12, at one of 18 or 24, and at 30. L assigns one reversal at 30. At zero retain +1 in all unassigned positions. Draw both ballots even on later override turns and replace only the assigned vote before publishing the pair. Dates in each intermediate window are uniform and independent by voter and window. Use both named voters separately. All assignments have left at tick 36.

## Intervention after tick 47

Freeze the six pairs at the end of the C3n early window. Relative to the vote at 48 the ages are as follows.

| Age | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Tick cast | 47 | 46 | 45 | 44 | 43 | 42 |
| Visible at 48 | Yes | Yes | No | Yes | Yes | No |
| Visible at 49 | Yes | No | Yes | Yes | No | No |

Preserve group identity, age, clock, rule, route and all future private and ballot draws. Continue all branches from 48 through 120 without further overrides. Publish 14 branches for each voter, route and rule.

| Branch | Construction |
| --- | --- |
| P, L | Continue the two histories unchanged. |
| P1 through P5 | In P replace the newest k whole pairs with the same positions from L. |
| L1 through L5 | In L replace the newest k whole pairs with the same positions from P. |
| HA, HO | Start from L. In HA set age 3 to two alternatives and age 6 to two originals. In HO exchange those two pairs. Keep all other positions unchanged. |

For k = 1 through 5 compare Pk minus L and P minus Lk. Each contrast preserves the direction from one reversal to four for the **unmatched** older history while holding the newest k pairs fixed. The two directions keep different backgrounds. They are dependent. This is a specified coupling of two simulations using common draws. A different coupling could produce different hybrid states. HA minus HO instead manipulates two fixed pairs. Every group has identical vote totals across HA and HO. Both panels at 48 are identical. At 49 age 3 has become age 4 and the other manipulated pair has departed. Treat this as a deliberately strong probe of order, separate from the natural P versus L effect.

## Structural result L482

Represent a roster by six age-ordered pairs. A shared time-indexed update function reads ages 1, 2, 4, 5, incorporating the fixed exposure route and common future inputs. Prove in Lean that agreement of ages 1 through 5 implies equality of the entire roster after one step and at every later step. Also prove that matching the currently visible four makes the next pair equal, and give a concrete equal-total, equal-panel example in this class that separates on the second update. The example establishes insufficiency in the class. It does not certify a probability for the five response rules.

Require a successful build and axiom guards before recording the theorem as proved. Independently require P5 and L to agree path by path from tick 48, and likewise L5 and P. Check identical panels and ballots at 48 for HA and HO. A single mismatch is an implementation failure. Recompute no discretionary verdict from the control. The proof concerns this update structure and leaves the implementation and quantitative effect sizes to independent checks.

## Measurements

Use every world. Let A and O be the fractions of ticks unanimous for the alternative and original respectively. All twelve votes must match. Division is 1−A−O and includes any blank. Target balance is (A−O)/2. Replacing one point of original unanimity with one point of alternative unanimity raises balance by one point. Balance also responds when division changes. Publish both targets separately so this distinction is visible.

| Field | Inclusive ticks | Outcome |
| --- | --- | --- |
| E | 53–64 | Early target balance. Every roster position has now voted since the intervention. |
| L | 109–120 | Late target balance at the old horizon. |
| D | 109–120 | Late fraction of ticks divided. |
| B | 49 | Alternative share among the two new ballots, HA minus HO only. |

The arm L and the late field L are distinguished by column. Take the first branch minus the second. Record E, L and D for P minus L, the ten two-direction comparisons and HA minus HO. Add B for the hidden-position comparison. Publish current roster counts and alternative ballot counts by tick. All 37 contrasts per voter, route and rule use paired means.

## Predictions and decisions

Each row assigns consecutive IDs in U, W, R, V, T order. V is primary because of C3n. Each model prediction requires both connected routes and both named voters. Each matching-depth claim additionally requires **both** transplant directions. Minimum means ≥+1 percentage point. Equivalence means the closed interval [−1,+1] points, keeping C3n's resolution.

| IDs | Comparison | Field | Region |
| --- | --- | --- | --- |
| L483–487 | P minus L | E | Minimum |
| L488–492 | P minus L | L | Minimum |
| L493–497 | P minus L | D | Equivalence |
| L498–502 | Match 1 | L | Minimum |
| L503–507 | Match 2 | L | Minimum |
| L508–512 | Match 3 | L | Minimum |
| L513–517 | Match 4 | L | Minimum |
| L518–522 | Match 1 | L | Equivalence |
| L523–527 | Match 2 | L | Equivalence |
| L528–532 | Match 3 | L | Equivalence |
| L533–537 | Match 4 | L | Equivalence |
| L538–542 | HA minus HO | B | Minimum |
| L543–547 | HA minus HO | E | Minimum |
| L548–552 | HA minus HO | L | Minimum |
| L553–557 | HA minus HO | D | Equivalence |

Require the first three rows for a natural shift with similar late division. Unlike C3n's separate target tests, this uses a signed balance and starts the early measurement after six free updates. For rules meeting the natural requirement report the earliest tested k from 1 to 5 for which every depth from k onward meets equivalence. Use the exact control at 5. This is a sufficient tested depth. Claim a sharp boundary only if every shallower positive depth refutes equivalence. For a rule without the natural effect, show the depth results without claiming erasure. The two tests at each depth reuse its intervals. A failed minimum by itself does not establish equivalence.

For the hidden-position probe require B and E for early transmission, and additionally L and D for persistent displacement with similar division. A conjunction reproduces only if all components reproduce, is refuted if any component is refuted and otherwise stays stated. Interpret individual components separately. No cross-rule pooling or selected subsets.

## Fresh sample and simultaneous bounds

Use Python 3.12 and the [pinned dependencies](../e2/requirements.txt). Draw 262,144 independent paired worlds per comparison, in 16 blocks of 16,384. Use NumPy PCG64 with SeedSequence([90500, b, s]) for zero-based block b and stream s. Use row-major float64 draws. Stream 0 supplies 240 private draws per world, tick order A then B, below 2/3 matching the group. Streams 1 through 5 in UWRVT order supply 240 ballot draws each. Stream 6 supplies four calendar draws per world in A then B order and earlier then later window, below 1/2 selecting the earlier date. Share draws across arms, voters and routes, and private signs and dates across rules. Tick zero has no random ballot.

Use 37 × 2 × 3 × 5 = **1,110** distinct two-sided intervals, including the local controls and matched-depth diagnostics. Use C3n's [empirical Bernstein construction](c3n-design.md#sampling-and-uncertainty). For n independent world differences in [−1,1] with sample variance s² (denominator n−1), set h = ln(4 × 1110 / 0.05) and radius

    sqrt(2 s² h / n) + 14 h / (3 (n−1)).

Balance is in [−0.5,0.5], division and ballot share in [0,1]. Check support and the worst-case radius using s² ≤ n/(n−1), below 0.96 points, before generating trials. Reproduce a prediction if every required interval lies in the registered region. Refute it if any is disjoint. Otherwise leave it stated. Use unrounded limits. Never extend the sample or change the clock or decision rule in response to the data.

## Checks and artifacts

Publish the implementation before full trials. Test clock boundaries, hidden positions, direction, support, closed thresholds and corruption with fixtures. Archive dates, cut states, actual ballot hashes, per-world counts, time curves, all rates, intervals and claims. Replay each rule. Independently reconstruct schedules and ballots from voter identities and scalar cutoffs. Verify every transplant, uninterrupted controls, all timing windows and decisions.

For a separate numerical comparison, propagate the five-pair transition law over future votes. Average over the observed states at the cut for every branch. These predictions integrate over future inputs while sharing the sampled prefix. For natural P and L and the fixed HA and HO edits also integrate over prefixes and intervention dates using the C3m finite-state law, and check natural late rates against C3n. Hybrid states depend on joint histories and do not use products of marginal laws. Report numerical discrepancies and any predictions outside the intervals without rescoring. Use 10^−11 absolute numerical replay tolerance and exact discrete replay.

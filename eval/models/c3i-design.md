# C3i · The Divided Crowd · Preregistration

[Milestone 27](https://github.com/weklund/mimetic-lab/milestone/27) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/e89f993745747c8704c82c3f1a5674e4808b431c)

In [C3h](c3h.md) the convex rule gained 11.41 and 11.61 percentage points when the display ages changed from 2,4,8,10 to 2,5,7,10. The former schedule kept odd and even voters apart. In its exploratory recount, most gains came from paired histories that had reached opposing internal consensuses without a whole-group hit. We know those outcomes. We will publish L216 through L245 and this design before implementing C3i or sampling new trajectories.

## Changing sources while holding time fixed

In C3h a single post had each age. Showing a different source at the same age requires a change to that clock. Use two groups A and B, six voters in each. On every tick one member of each group updates. The two voters act simultaneously from the prior state. Visit slots 0 through 5 repeatedly in both groups, oldest first, for 120 ticks (twenty circuits, 240 ballots). The two new posts have the same date. An updated vote replaces that person's old position. Both choices are committed before measuring any outcome. Keep voting after a hit.

At tick t each voter sees exactly four positions posted at dates t−1, t−2, t−4, t−5, blanks included. Their ages are **1, 2, 4 and 5 ticks in every arm**. Use one fixed four-bit routing rule per arm, in that age order. A zero means use one's own group, a one means use the other group. Routing is reciprocal. At each lag the two panels between them display both posts from that date exactly once. Only their recipients change. For example 1100 swaps the two newest sources and keeps the two oldest local. Test all sixteen routings, including 0000 (all local) and 1111 (all across).

Each fully observed post reaches four distinct other voters at the four fixed dates before replacement. Each voter has four sources and four recipients in the repeating schedule. Check all 120 ticks per arm, all posts from ticks 1 through 115 and both panels, including the opening and closing boundaries. Total exposure count, mean age three, weight seven, signal law and voting order stay fixed. Consecutive panels in the **same group** share a post for each equal bit pair at ages (1,2) and (4,5). The number can vary across routings. Match this quantity in the two main two-cross comparisons.

## Which voters can reach each other?

Place a directed edge from a source (group, slot) to the voter who sees it. Given a recipient (g,s), the source at age j is (g XOR bit(j), s−j modulo six). Verify reachability on the twelve positions. Fourteen routings connect all twelve. Two partition them into two components of six.

- **0000** separates A and B.
- **1001** crosses at the odd ages. The value group XOR slot parity is preserved along every edge. It changes the membership of the two components while keeping them disconnected. Two cross-group displays alone need not let a post reach the whole population indirectly.
- **1100 and 0011** both connect all twelve and match 0000 on two shared positions across consecutive panels in a group.
- **1010, 0101 and 0110** all connect the population and match 1001 on two cross-group displays and zero shared positions. This comparison changes reachability at fixed timing, cross-group count and consecutive overlap.

The interventions change specific directed edges. They can change which paths return to a voter and how long propagation takes. Effects apply to these routings. They cannot establish that reachability alone explains the contrast in C3h. Count sources from the other group per panel. One such source implies a recurring connection for each of the twelve voters.

## Ballots, openings and controls

Keep the [C3h ballot law](c3h-design.md#common-process). The external alternatives are Alex (+1), Casey (−1) and abstention (0). Draw one fair latent sign H for both groups together. Conditional on H each voter independently receives a new private sign x matching H with probability 2/3. A shared signal direction can induce agreement even when there is no path between the groups. Multiply the signed panel sum by 7/4. At positive lead q use U = 1, W = √q, R = q, V = q² and T = 1 for q ≥ 3 and zero otherwise. Extend by odd symmetry, zero at ties. Normalize each response to root mean square two on integer leads one through four. With y equal to signal plus pressure, ballot weights in Alex, Casey, blank order are 2^(y/2), 2^(−y/2), 2. Select the first cumulative probability strictly above the draw. Run the zero-pressure O control once per opening.

Initial dates are −5 through 0, stored in chronological order as A then B at each date. Initial positions have the following distributions.

- The **primary** opening has eleven blanks followed by one Alex in B at date zero.
- The **split** opening randomly permutes five Alex, five Casey and two blanks over the twelve slots.
- In the **opposed** opening every A voter supports Alex and every B voter supports Casey. This is a separate stress test. No opposing outcome at date zero is counted.

Two implementation checks have no claim IDs. First, replay C3h's 248A inputs under 0000. Alternating the two chambers in chronological order must reproduce all ten earlier ballot hashes because a within-group delay of j corresponds to 2j old updates. The new endpoint observes only completed ticks, so also report any earlier one-update hits missed by this clock. Second, swapping A and B on every odd date, including their signals and ballot draws, toggles the route bits for odd lags (XOR 1001). Check on fixed inputs that it swaps exactly those ballots for every routing. The primary and split opening laws are invariant under that relabeling. Opposed is not. This explains why 1001 can serve as a disconnected control even with two cross-group positions. Named-group outcomes need not be invariant.

## Endpoints

Use the independent paired world as the sampling unit. A **hit** requires all twelve to name the same nonzero target after a completed tick through 120. **Opposition** means both named groups are internally unanimous on opposite targets at the same tick. Ever opposed counts a world even if it also hits, in either order. Measure first hit and first opposition (121 on misses), each group's first internal unanimity, first target and alignment with H, current and cumulative hits and opposition at every tick, terminal hit and a hit sustained for six further ticks. Report opposition without a hit separately. For the two disconnected routes also distinguish opposition of the actual components from opposition of the named groups. These diagnostics do not rescore claims.

## Predictions before sampling

Compute the following 22 paired differences for every rule and opening. Use hit probability unless otherwise specified. Average equally over the listed routings within each index, then over indices. All reference arms use the same inputs as the treatment. A single source across groups means one of four positions on every tick in both panels.

| Label | Comparison |
| --- | --- |
| 15 individual routes | Each nonzero route minus 0000 |
| One | All four one-cross routes minus 0000 |
| Two | All five connected two-cross routes minus 0000 |
| Three | All four three-cross routes minus 0000 |
| Matched | Mean of 1100 and 0011 minus 0000 |
| Reach | Mean of 1010, 0101 and 0110 minus 1001 |
| Opposition | Probability of ever opposing under 0000 minus its mean under 1100 and 0011 |
| Extra | 1111 minus the mean of the four one-cross routes |

Assign IDs in U, W, R, V, T order within each row. When two openings are named, both must pass separately. All marks are percentage points.

| IDs | Forecast | Openings |
| --- | --- | --- |
| L216 to L220 | One raises hits by at least 5 | Primary and split |
| L221 to L225 | Matched raises hits by at least 5 | Primary and split |
| L226 to L230 | Reach raises hits by at least 5 | Primary and split |
| L231 to L235 | Opposition falls by at least 5 in the matched comparison | Primary and split |
| L236 to L240 | Matched raises hits by at least 5 | Opposed |
| L241 to L245 | Extra lies within [−5,5] | Primary and split |

The large convex exception motivates positive tests, including a prediction of diminishing returns after the first cross-group source. Apply the same five-point benchmark even where C3h suggests it will fail. Report raw rates to expose low baselines. As a diagnostic, find the lowest cross-group count among one, connected two, three and four (1111) with lower bounds at least five in both primary and split. Also report the lowest count at which **every connected routing of that count** clears five in both openings. Report none if absent. These are finite-grid results, without assuming monotonicity or a universal threshold. No post hoc substitutions.

## Precision and decisions

Use 32,768 independent worlds per opening. All routings in a world share starting state, latent sign and private signals, plus the same ballot draws within a response family. For each difference the paired value lies in [−1,1], including the averages. Use two-sided simultaneous 95% Hoeffding intervals with a Bonferroni correction over 330 distinct estimates (22 × 3 openings × 5 rules). Radius in probability units is 2 √(log(13200) / (2 × 32768)), about 2.406 percentage points. Use the [support check](../feasibility.py) before trials. This radius permits equivalence. Neither support nor precision guarantees a given outcome.

For a minimum, reproduce when every required lower bound reaches 5 and refute if any upper bound falls below 5. For equivalence, reproduce when every interval lies wholly inside the closed band and refute if any interval lies wholly outside it. Otherwise leave stated. Use unrounded limits. Do not add draws, change thresholds or substitute outcomes.

## Reproducibility and scope

Use Python 3.12 and [pinned NumPy](../e2/requirements.txt). Generate row-major float64 uniforms using PCG64 via SeedSequence([84216, opening, stream]) with openings 0 primary, 1 split and 2 opposed. Stream 0 has 241 columns per world. H is positive below .5 in the first column. The remaining columns match H below 2/3. Use A then B within each tick. For split, stably sort twelve stream 1 uniforms per row and apply the indices to five +1, five −1 and two zeros. Streams 2 through 7 provide 240 ballot uniforms per row for O, U, W, R, V and T respectively, also A then B at each tick.

Run 243 cells (three openings, each with O and sixteen routings for five rules), 7,962,624 histories and 1,911,029,760 ballots. Archive the routing census, openings, per-world events, per-tick curves, per-cell SHA-256 of row-major signed ballots, summary counts, intervals and decisions. Replay every cell. Independently reconstruct the graphs and ballots, count the events and rescore the claims. Test corrupted data. Disclose departures from this design.

The lab assigns two groups, information paths, response rules and external targets. No human evidence, reciprocal escalation of desire, expulsion or subsequent peace is measured. These simulation results can change only the stated model claims. G4 and #66 remain open.

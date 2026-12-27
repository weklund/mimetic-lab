# C3g · First Exposure versus Repeated Reinforcement · Preregistration

[Milestone 25](https://github.com/weklund/mimetic-lab/milestone/25) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/ee3c93fdab158775e7f2ebf0bde9b08cd1ac100c)

[C3f](c3f.md) moved all four appearances of a position two turns earlier. Its exploratory breakdown found gains of 13.28 and 24.34 percentage points under linear R and convex V, with each of the other three gains below three points. The pooled speed gap narrowed slightly after update 180. The overlap effects had opposite signs at fast and delayed timing, nearly cancelling in the average. We therefore keep adjacent overlap fixed within each grid. We know those results. We will publish this design and L166 through L190 before implementing C3g or generating its trials.

## What counts as reinforcement?

Take a vote posted at update 30. In one schedule it appears at 31, 35, 36 and 39. We can delay only its debut until 33, or instead leave 31 alone and move the other three appearances to 37, 38 and 41. Crossing both changes lets us measure whether either depends on the other.

A **first exposure** is a post's earliest display to another voter. **Repeated reinforcement** means later displays of that same position to three further voters. Each sees it once. A display can support either side or show a blank. The mechanism is recirculation in a group, with no individual memory or automatic increase in a vote's weight. A voter who reaffirms a position creates a fresh post. We assign the whole schedule, so propagation through subsequent ballots is part of the effect.

## Common process

Keep the [C3f](c3f-design.md) process. Twelve voters update in cyclic order, oldest position first, for twenty rounds (240 updates). Targets Alex (+1) and Casey (−1) are external. Abstention is zero. The primary opening has eleven blanks and one Alex in the newest slot. The split opening randomly assigns five on each side and two blanks. Treat opening positions as successive posts at dates −11 through 0. A new vote replaces that voter's previous position. Do not stop at unanimity.

Each turn t shows the positions at dates t−j for four distinct lags j in 1 through 11. The actor's own old vote has lag twelve. Multiply the signed sum by 7/4, including blanks. For each group draw a fair sign H once. Each turn a fresh independent private signal x matches H with probability 2/3. For positive lead q use sign U = 1, diminishing W = √q, linear R = q, convex V = q², or threshold T = 1 if q ≥ 3 and zero otherwise. Extend by odd symmetry, with zero at ties. Multiply each function by its fixed factor for root mean square two on leads 1, 2, 3, 4. Do not recalibrate at seven. The control O always has zero pressure. With y = x + pressure, ballot weights for Alex, Casey and abstention are 2^(y/2), 2^(−y/2) and 2.

## Factorial schedules

First letter E or L gives early or late debut. Second letter gives early or late repeats. Numbers are lags in updates. A grid keeps the number of shared posts on consecutive turns fixed, including blank slots.

| Grid | EE | EL | LE | LL | Shared |
| --- | --- | --- | --- | --- | ---: |
| P · primary | 1,5,6,9 | 1,7,8,11 | 3,5,6,9 | 3,7,8,11 | 1 |
| C · clustered repeats | 1,5,6,7 | 1,7,8,9 | 3,5,6,7 | 3,7,8,9 | 2 |
| M · equal total shift | 1,6,7,9 | 1,7,8,10 | 4,6,7,9 | 4,7,8,10 | 1 |

P moves each affected appearance two updates. That advances one display by two versus three displays by six updates in total. C uses the same shifts with contiguous repeats. M advances the debut by three or each repeat by one. Its EL and LE panels have the same mean age. M tests an explanation based on total advancement alone. The change of spacing and recipients across grids precludes attributing differences between grids solely to age or overlap. These grids move the first-to-second gap within a grid too. They do not split the exact historical C3f estimate.

Record all 240 panels, lag sums and adjacent intersections per schedule. Verify from the dates that posts 1 through 229 each reach four different other voters before replacement. The last eleven posts have incomplete follow-up and openings are left truncated. Retain those turns in the outcome.

## Estimands and predictions

A hit means **all twelve** name the same nonzero target at least once after an update through 240. For every opening, grid and rule separately, use EE, EL, LE and LL as paired hit indicators. Average each contrast across 16,384 independent indices. Positive means greater probability under earlier display, except that the interaction indicates complementarity and the balance favors earlier repeats.

| Quantity | Within-index formula |
| --- | --- |
| A · advance debut | ((EE − LE) + (EL − LL)) / 2 |
| B · advance repeats | ((EE − EL) + (LE − LL)) / 2 |
| D · repeats minus debut | B − A = LE − EL |
| J · advance both | A + B = EE − LL |
| I · interaction | (EE − LE) − (EL − LL) |

Score the following in U, W, R, V, T order within each row. All thresholds use percentage points. Keep C3f's five-point minimum as the scale for a meaningful gain. Test each lever even for rules we expect to respond weakly.

| Claims in order | Opening and grid | Forecast |
| --- | --- | --- |
| L166 to L170 | Primary P | A ≥ 5 for each family |
| L171 to L175 | Primary P | B ≥ 5 for each family |
| L176 to L180 | Primary P | D ≥ 5 for R and V, D within [−5,5] for U, W and T |
| L181 to L185 | Split P | Same D predictions under a divided start |
| L186 to L190 | Primary M | D within [−5,5] for each family |

The comparative forecast uses C3f's concentration in R and V and the three opportunities to recirculate a post. If total advancement explains the difference, balancing it should remove any practically important gap. An equivalent D alone cannot distinguish two strong effects from two weak ones. Report A and B alongside it. Grid C, split M, joint effects and interactions are registered diagnostics without extra claim IDs. Report all results, including unfavorable ones. No pooling for decisions.

## Decisions and precision

Use two-sided simultaneous 95% Hoeffding intervals with Bonferroni over all 150 estimates (two openings × three grids × five rules × five contrasts). The independent unit is the index within opening. Arms share signals and, within rule, ballot draws. Never treat four arms or repeated readings as independent. For span w, radius = w √(log(6000) / (2 × 16384)) in probability units. A, B, D and J lie in [−1,1], I in [−2,2]. The respective radii are 3.259 and 6.518 points. Apply the [support check](../feasibility.py) before generating paths. These supports allow the minima and the ordinary radius allows equivalence. Neither guarantees power near a boundary.

- Reproduce a minimum when the lower endpoint reaches five. Refute if the upper endpoint is below five.
- Reproduce equivalence when the entire interval is inside the closed band. Refute when the interval misses the band.
- Otherwise leave the claim stated. Use unrounded values. No reweighting, added seeds, replacement endpoints or retuning.

Also archive first hit time (241 on misses), counts by first target and alignment with H, hits by 12, current unanimity at 240, any unanimous run continuing twelve more turns, and cumulative and current counts at every turn. Check that given rule, H and unanimous side, survival for the next twelve draws has identical probability across all schedules. All four positions must agree while unanimity persists. These checks do not change a verdict.

## Reproduction protocol

Use Python 3.12 and [pinned NumPy](../e2/requirements.txt). Use PCG64 via SeedSequence([82166, opening, stream]) with 0 primary and 1 split. All arrays are float64 uniforms drawn in row-major order, one row per index.

- Stream 0 gives 241 columns. H is positive below .5 in the first, and the signals match H below 2/3 in the remaining columns.
- For split, stably sort twelve stream 1 uniforms per row. Use the indices on five +1, five −1 and two zeros.
- Streams 2 through 7 give 240 columns for O, U, W, R, V and T respectively. Use the first cumulative probability strictly above the draw in the order Alex, Casey, abstention.

For each opening run O once then grids P, C, M in order, EE, EL, LE, LL within each and U, W, R, V, T within each schedule. This gives 122 cells, 1,998,848 paths and 479,723,520 updates. Archive opening bytes and all ballots, schedules, curves, counts, intervals, decisions and hashes. Replay all updates. Independently reconstruct schedules, outcomes, contrasts and intervals from archives and check scalar transitions in every cell. Exercise corruption checks and disclose any departures from this design.

These tests quantify simulation error conditional on assigned response rules. There is no measurement of human behavior, origin of hostility, expulsion or restoration of peace. No result settles G4 or closes #66.

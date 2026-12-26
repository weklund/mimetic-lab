# C3f · Transmission Speed versus Panel Overlap · Preregistration

[Milestone 24](https://github.com/weklund/mimetic-lab/milestone/24) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/e05cfb419a476ca6aacb5e3d272b0ee60d70cbb8)

[C3e](c3e.md) found that seeing the newest four positions instead of a fresh random four raised the probability of unanimity by 11.94 percentage points at weight seven. Linear reinforcement supplied 61.44% of the extra hits. We know those findings. This design and L153 through L165 will be published before implementing C3f or generating new trials.

A new vote immediately enters the newest-four panel. Three of four people remain visible from one turn to the next. The random panel changes both features and may skip a vote entirely. We separate **transmission speed**, how soon a public position is visible, from **panel overlap**, how many of the same positions appear on consecutive turns. This is an experiment on exposure schedules. These operational choices come from the lab.

## Fixed process

Keep the [C3e](c3e-design.md) process at total weight **seven**. Twelve voters choose Alex (+1), Casey (−1) or abstention (0). Both targets are external. Visit one voter at a time, oldest position first, in a cyclic order for twenty rounds, 240 updates. Each new vote replaces its owner's previous position. The primary opening has eleven blanks then one Alex. The split opening randomly assigns five supporters per side and two blanks. Count opening slots as if they had been posted one turn apart. Keep drawing after a hit.

At update t, lag j shows the position posted at t−j. Lag one is the most recent position. Lags one through eleven identify distinct other people with still-current positions. Lag twelve would be the actor and is forbidden. Include blanks. The effective lead is seven times the signed panel sum divided by four. The weight is set once. Only the positions and their influence change.

Use one fair latent sign H per group. Draw fresh private signs x independently given H, matching it with probability 2/3. For each private pressure function use zero at ties and odd symmetry. At positive magnitude q use U = 1, W = √q, R = q, V = q² and T = 1 for q ≥ 3 and zero otherwise. Fix each scale to root mean square two over integer leads one through four as in C3e. With y = x + pressure, ballot weights for Alex, Casey and abstention are 2^(y/2), 2^(−y/2) and 2. Include O, one control with zero influence per opening.

## Primary schedules

A schedule lists lags shown at every update. All controlled schedules show every vote exactly four times before it expires, given enough follow-up. The first vote appears on the next turn in fast schedules and after two intervening turns in delayed schedules. Delaying a schedule moves **all four** appearances by two turns. We manipulate opportunities to observe and keep voting frequency fixed.

| Panel | Lags | First, mean, last | Shared with previous panel |
| --- | --- | --- | ---: |
| F0 | 1, 4, 6, 9 | 1, 5, 9 | 0 |
| F2 | 1, 2, 8, 9 | 1, 5, 9 | 2 |
| D0 | 3, 6, 8, 11 | 3, 7, 11 | 0 |
| D2 | 3, 4, 10, 11 | 3, 7, 11 | 2 |
| F3 | 1, 2, 3, 4 | 1, 2.5, 4 | 3 |
| D3 | 3, 4, 5, 6 | 3, 4.5, 6 | 3 |
| S | Uniform four of eleven, redrawn at each visit | Variable | Variable |

A lag set L shares as many positions with the preceding panel as there are members of L also in L+1. The fixed factorial uses the first four rows. Within delay, the overlap change holds first, mean and last appearance fixed for every vote. It also changes spacing, the variance of ages and patterns of reuse at longer lags. The schedule effect cannot be ascribed uniquely to adjacent overlap. F3, D3 and S are separate benchmarks. Show the exact identity F3 − S = (F3 − D3) + (D3 − S). The second term can include overlap, selection and other aspects of timing.

## A second way to vary overlap

Use two templates P = (1,2,3,4) and Q = (1,6,7,8). Cycle through **PQPQ** for alternation and **PPQQ** for blocks. Each index gets one uniform phase b from 0 to 3, shared across arms. For the update with zero-based number t and delay d = 0 or 2, select template index (t − d + b) modulo four and add d to every lag. Call the arms FA, FB, DA, DB, with suffixes A for alternation and B for blocks.

- Both schedules spend half their time on each template. At each speed they have identical marginal lag histograms over 240 turns. Over a complete period the mean adjacent overlap is 0.5 for alternation and 1.5 for blocks. A P to P transition shares three, P to Q zero, Q to Q two and Q to P one. Report actual overlap across the 239 transitions.
- Every vote appears at lag 1+d. For each j in 2, 3, 4, exactly one of j+d and j+4+d shows it because these turns have the same phase. Thus every vote has four scheduled appearances, and the delayed variant shifts the same appearances. Their spacing can differ across votes and between schedules. The block contrast also changes serial order beyond adjacent turns.
- The fixed and rotating comparisons control different features. Do not pool them or treat them as equal changes in overlap. They probe whether the direction survives a second construction.

## Outcomes

Use a hit when all twelve current positions first name the same side at any update through 240. A hit followed by twelve further unanimous updates on that side counts as sustained, even after a broken first hit. Score first time as the update number or 241 for a miss. Retain every path. Report first target, hits by update 12, terminal and sustained agreement, capped time, and cumulative and current agreement at every update. Report per-rule estimates and both openings. All unregistered breakdowns are descriptive.

Check the lag histogram, adjacent overlap distribution by common posting identity, and first appearance and lifetime count distributions of generated ballots with eleven subsequent visits (updates 1 to 229). Include never shown as a category. Record these per schedule and opening once, since they do not depend on response. Check no self or duplicate positions and exact four appearances for every fully followed vote under each controlled schedule. Verify the shift by two, four phases, balanced template counts, and schedule arithmetic on paper or with fixed examples **before trials**. At unanimity all panels give the same signed lead until a break. Check the resulting conditional one-round survival formula for every rule, both sides and latent signs as an analytic control.

## Estimands and decisions

Unless indicated, use the primary opening and mean hit probability over all five rules equally. Average within index before comparing indices. F and D mean fast and delayed. On the fixed grid define

- Speed = ((F0 − D0) + (F2 − D2)) / 2.
- Overlap = ((F2 − F0) + (D2 − D0)) / 2.
- Interaction = (F2 − D2) − (F0 − D0).
- Speed − |overlap| is the smaller of F2 − D0 and F0 − D2. Test both diagonals. A refutation by itself cannot show that overlap dominates.
- For the rotation comparison replace 0 and 2 by A and B respectively. For time savings use delayed minus fast. Report both simple effects of each factor, both averages and the interaction. These are differences in the assigned schedules. They need not sum to the C3e difference.

| Claim | Comparison | Threshold |
| --- | --- | --- |
| L153 | F3 − S, replication | ≥8 points |
| L154 | Speed | ≥5 points |
| L155 | Overlap | ≥5 points |
| L156 | Speed minus absolute overlap | ≥5 points on both diagonals |
| L157 | Interaction | Within ±10 points |
| L158 | F3 − D3, speed with three shared | ≥5 points |
| L159 | D3 − S | Within ±5 points |
| L160 | Speed on rotating panels | ≥5 points |
| L161 | Blocks minus alternation, averaged over delays | ≥5 points |
| L162 | Split opening, speed minus absolute overlap | ≥5 points on both diagonals |
| L163 | Speed for the linear rule alone | ≥10 points |
| L164 | Capped time saved by speed | ≥12 updates |
| L165 | Speed effect on sustained agreement | ≥5 points |

Eight points preserves about two thirds of the prior gap. Five means one additional group in twenty. The interaction allows two such changes. The larger linear prediction reflects its earlier contribution. Twelve updates give everyone a turn. These are prospective lab thresholds.

Use 16,384 independent group indices per opening. Construct 15 simultaneous two-sided Hoeffding intervals for the 13 rows with two components each for L156 and L162. Add and subtract range width × √(ln(600)/(2 × 16384)) from each mean. Use width 2 for probability differences, including averages of two differences, 4 for the interaction and 480 for time savings. This gives at least 95% simultaneous coverage by Bonferroni under independent indices. The intervals measure simulation error only.

Use unrounded endpoints. Reproduce a minimum if its lower endpoint reaches the limit and refute if the upper endpoint falls short. For equivalence require the entire interval inside the closed band. Refute only when the interval lies entirely beyond either end. Any failed component refutes the row. Require all components to pass for reproduction. Leave every other case stated. No tuning or replacement of a failed claim.

## Feasibility, draws and archive

Apply the [bound](../feasibility.py) before running. Binary differences and their averages are in [−1,1], interaction in [−2,2], and capped time differences in [−240,240]. These bounds permit the proposed minima. Half-widths below 2.8 points for ordinary differences and 5.6 points for the interaction allow the equivalence decisions. These are necessary checks. Shared draws constrain the joint trajectories. No population effect is guaranteed.

Use Python 3.12 and pinned NumPy. Use PCG64 via SeedSequence([81153, opening, stream]), opening 0 primary and 1 split. Arrays are row-major with one row per independent index. All arms in a row share inputs. The two openings are separate.

- Stream 0 gives 241 float64 uniforms per row. H is positive below .5 in the first column and the following signals match H below 2/3.
- In split, sort twelve stream 1 uniforms per row stably and use those indices on five +1, five −1 and two zeros.
- Stream 2 gives 240 independent int32 integers per row in [0,330) for S. Use zero-based lexicographic combinations of four distinct other positions indexed oldest to newest. Stream 3 gives one int32 integer in [0,4) per index for phase.
- Streams 4 to 9 give 240 float64 uniforms per row for O, U, W, R, V, T respectively. Use the same ballot draws across schedules within each rule. Choose the first cumulative probability strictly above the draw.

Run O once, then F0, F2, D0, D2, F3, D3, S, FA, FB, DA, DB with U, W, R, V, T inside each. In two openings that gives 112 cells, 1,835,008 paths and 440,401,920 updates. Retain opening positions, phases, sample draws, all ballots, diagnostic counts, time curves, cell totals and decisions. Replay every update. Recount all events and schedule diagnostics independently from the archives, check scalar transitions in every cell and test corrupted inputs. Disclose any implementation correction against the published design.

No human behavior is measured. This models assigned schedules, external targets and synthetic ballots. It omits the origin of conflict, expulsion, violence and subsequent peace. The comparison changes no Girard claim and leaves #66 open.

# C3e · Visibility versus Accumulated Weight · Preregistration

[Milestone 23](https://github.com/weklund/mimetic-lab/milestone/23) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/f66cc82e861443687749cd450a343531a7b562a0)

We know the [C3d results](c3d.md). Counting all eleven other positions instead of the four newest raised the mean chance of unanimity by 41.96 points. That comparison changed visibility, recency and the maximum possible lead together. Calibrating the curves on a wider range made hits rare. Here we keep the original curves fixed and cross exposure with weight. Commit and publish this design and L141 through L152 before implementation or new draws.

## What can a person see?

Use [C3d's stochastic process](c3d-design.md#stochastic-model). Twelve people choose between two external targets Alex (+1) and Casey (−1), or abstain (0). The oldest position is replaced first, in cyclic order for twenty rounds. Each of 240 visits replaces one person's position. No one sees their own. Every other person contributes at most one current position, including a zero for an abstention. Everyone can revise. Keep observing after unanimity.

The primary opening has eleven blanks and one Alex, newest. The split opening uniformly permutes five Alex, five Casey and two blanks. A fair latent sign H is fixed per group. At each visit the actor's fresh private signal x matches H with probability 2/3 and otherwise takes the opposite sign. Signals are independent given H. The opening carries no information about H.

Cross three visibility rules with total weights **4, 7 and 11**. If n positions are visible and their signed sum is s, use effective lead **d = w × s / n**. Never divide by the number taking sides. The largest possible magnitude is w for every panel. Compute the product before the division.

| Code | Panel at each visit | Calculation at weight w |
| --- | --- | --- |
| A | All eleven others | w × s / 11 |
| S | Fresh uniform sample of four distinct others | w × s / 4 |
| R | The four most recent others | w × s / 4 |
| C | Additional sensitivity arm with all eleven visible | Clip the unscaled sum to [−4,4] |

Use A4, S4, R4 and so on as panel names. The letter R in a **rule** name still means linear. The comparison A versus S changes breadth while keeping the expected signed lead equal at any fixed roster. Each other position is included with probability 4/11, so the expected sampled sum is 4/11 of the full sum. Nonlinear pressure, discrete votes and feedback allow their outcomes to differ. R versus S probes recency and repeated overlap at fixed breadth. C versus A4 checks the choice of normalization. For example, in a group with a net lead of three among the eleven, C gives three and A4 gives 12/11.

Weight is a multiplier on the visible fraction supporting one side minus the fraction supporting the other. In S11 or R11 each visible vote counts for 2.75 units. It is a designed amplification, with no new people or evidence. Visibility here refers to whose positions enter the vote. People have no separate response to seeing a larger number of faces.

## Five responses, one control

Use the same five odd response functions as in C3d, each zero at ties. At positive magnitude q use U = 1, W = √q, R = q, V = q², T = 1 if q ≥ 3 and 0 otherwise. Multiply by the same family-specific constant that gives root mean square 2 on integer magnitudes 1 to 4. Never recalibrate by arm. Apply the curves to fractional leads and extend through eleven. Given private input x and pressure f(d), put y = x + f(d). Draw A, C or abstention in that order with weights 2^(y/2), 2^(−y/2) and 2. Use O with zero pressure once per setting.

Two controls are mandatory. First, common draws must give identical U paths across the three weights within each panel, and for C versus A4. A sign-only pressure ignores positive rescaling. Second, conditional on the same unanimous side and latent H, all panels of equal weight give exactly the same chance of holding for twelve more visits. While unanimous, every visible position agrees. Each next actor sees the same d of magnitude w. Survival is p¹² for p the one-step probability of confirming the side, averaged over x conditional on H. C uses w = 4 here. Check all five rules, both orientations and H values. This equality says nothing about the chance of first reaching unanimity or which side reaches it.

## Outcomes and contrasts

A hit requires all twelve current positions to agree on a named target simultaneously at any time from update 1 through 240. Capped time is the first such update or 241 for a miss. Sustained agreement requires some hit and twelve further consecutive updates with the same unanimous target. Retain every group. Record which side hits first, whether that side matches H, the number of hits by update 12, terminal unanimity, and trajectories of current and cumulative unanimity. Record absolute effective lead and absolute pressure by cell, averaged over all updates. Report the five rules separately as well as the averages. A match with H is a model outcome and confers no moral or factual status on a target.

Unless marked otherwise use primary hit probability, average all five rules equally within each independent group index and then average indices. Use the following decomposition on A and S. Write the cell name for its outcome.

- Weight Wt = ((A11 − A4) + (S11 − S4)) / 2.
- Visibility Vis = ((A11 − S11) + (A4 − S4)) / 2.
- Interaction = (A11 − S11) − (A4 − S4).
- The C3d difference A11 − R4 equals (S4 − R4) + Wt + Vis. This allocation gives both orders of changing visibility and weight equal importance after switching from recent to random selection at weight four. Also show the alternative route via R11 and the two simple effects of each factor. Attribution can depend on the route.

For the dominance test Wt − |Vis| equals the smaller of A11 − S4 and S11 − A4. Test both contrasts against the stated minimum. This guards against calling a large negative visibility effect small. The prediction concerns an average, so inspect the individual cells for cancellation.

| Claim | Registered test | Decision boundary |
| --- | --- | --- |
| L141 | Replication of A11 − R4 with fresh draws | ≥30 points |
| L142 | Weight, A11 − A4 | ≥20 points |
| L143 | Weight, S11 − S4 | ≥20 points |
| L144 | Wt − \|Vis\| | ≥15 points |
| L145 | Visibility A − S, at 4 and 11 separately | Each within ±5 points |
| L146 | Visibility A7 − S7 | ≥5 points |
| L147 | Endpoint interaction | Within ±10 points |
| L148 | Recency R − S, at 4, 7 and 11 separately | Each within ±5 points |
| L149 | Sustained, 11 minus 4, A and S separately | Each ≥15 points |
| L150 | Capped time, 4 minus 11, A and S separately | Each ≥24 updates |
| L151 | Split opening Wt − \|Vis\| | ≥15 points |
| L152 | Clipping C minus proportional A4 | ≥5 points |

These are lab choices. Thirty points retains most of the prior 41.96-point gain. Twenty is about half. Fifteen requires a substantial difference after allowing for the alternative. Five points is one group in twenty. The interaction permits twice that difference. Twenty-four updates give each person two turns. Equivalence refers to the indicated band, with evidence required on both sides.

Use **19** two-sided simultaneous Hoeffding intervals on paired index-level contrasts. The component counts in table order are 1,1,1,2,2,1,1,3,2,2,2,1. For each add and subtract range width × √(ln(760)/(2 × 16384)) from the observed mean. Width is 2 for ordinary probability differences, 4 for the interaction and 480 for time savings. This gives at least 95% joint coverage via Bonferroni under independent indices, regardless of within-index dependence. For a minimum require the unrounded lower endpoint at or above it. Refute if the upper endpoint is strictly below. For equivalence require the entire interval inside the closed band. Refute if the entire interval lies outside on one side. Reproduce only if every component passes, refute if any fails, otherwise leave stated. Report component intervals. Treat all other summaries as descriptive. Intervals measure simulation error only.

## Feasibility and budget

Use the [contrast bound](../feasibility.py) before trials. Ordinary differences lie in [−1,1], time differences in [−240,240] and the interaction in [−2,2]. For within-panel weight effects one of five rules (U) is invariant, giving tighter outer maxima of 0.8 and 192 updates. C versus A4 also leaves U unchanged. These outer bounds permit the minima. The half-widths are below 2.85 points for ordinary differences and 5.7 points for the interaction, so the equivalence bands have room for a decision. Shared random numbers restrict joint paths. These checks are necessary, with no claim that a particular population mean is attainable. Verify the panel arithmetic on fixed rosters, including ties, a single voice, opposing groups, partial agreement and unanimity, before drawing trials.

Use 16,384 independent indices per setting. Two settings, 51 cells each, give 1,671,168 paths and 401,080,320 updates. Use fresh Python 3.12 and pinned NumPy PCG64 streams with SeedSequence([80141, setting, stream]), settings primary 0 and split 1. All arrays are row-major, one row per index.

- Stream 0 gives 241 float64 uniforms per row. H is positive below .5 in column zero. Signals match H below 2/3 in the next 240 columns.
- For split use stream 1 to sort twelve fresh uniform keys per row stably, applying the resulting indices to five +1, five −1 and two zeros.
- Stream 2 draws 240 integers per row using Generator.integers(0,330,dtype=int32). Index all four-element combinations of positions 0 through 10 in lexicographic order, oldest to newest among the eleven others. Reuse these sample indices in S across weights and rules.
- Streams 3 through 8 give 240 ballot uniforms per row for O, U, W, R, V, T respectively. Share a rule's ballot uniforms across panels and weights. Select the first cumulative probability strictly above the draw. Openings, signals and H are common to every arm within an index. Sharing reduces irrelevant differences without making paths independent observations.

Archive O first, then A, S and R in order, each at 4, 7, 11 with U, W, R, V, T within weight, then C in the same rule order. Keep initial positions, every ballot, all cell summaries, all 19 comparisons and the time curves. Regenerate every choice, recount outcomes independently from the archive, and check scalar transitions across every cell. Test corruption detection, cutoff equality, the controls and exact decomposition. Disclose implementation corrections against the design. Do not tune after scoring.

This is a simulation of assigned openings and pressure laws. It omits prior rivalry, the origin of a crisis, collective violence and subsequent peace. No outcome upgrades G4, identifies a human mechanism or resolves all of #66.

# C3f · Transmission Speed versus Panel Overlap

[Milestone 24](https://github.com/weklund/mimetic-lab/milestone/24) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66) · [Preregistration](c3f-design.md) · [Claim map](../../claims/claims.yaml) · [Results](../c3f/results.json)

**When a vote appeared mattered more than how many of the same people stayed visible.** On the primary schedules, moving each appearance two turns earlier raised the chance of unanimity from 16.97% to 25.46%. Showing two of the same positions on consecutive turns instead of zero changed the average by just 0.007 percentage points. The intervals rule out a five-point gain from these particular increases in overlap. Small effects in either direction remain possible.

The earlier [C3e](c3e.md) result replicated. The newest four beat a random four by 12.00 points. Delaying the newest window by two turns reduced its advantage by 7.33 points. The remaining 4.67 points combine other differences between a fixed window and random sampling. We cannot assign that remainder to overlap.

![Effects of speed and adjacent overlap on unanimity, with simultaneous intervals and a five-point reference line](../c3f/timing.svg)

We published [thirteen claims and the design](https://github.com/weklund/mimetic-lab/commit/a6e8ef187c431b752149e422b7c65f5ce431c2fd) before [implementation](https://github.com/weklund/mimetic-lab/commit/947b831fbb24c1807bd9363b30798f7b7523cfa5) and [trials](https://github.com/weklund/mimetic-lab/commit/e0b368319e8cad3ea5404688909d1e5047e49289). Six claims reproduced under the preregistered rules, two were refuted and five remain open. No earlier claim changed.

## How we separated the schedules

Twelve people can name one of two outside targets or abstain. They take twenty turns each in cyclic order. Each visit replaces that person's standing position. The primary opening has one vote for Alex, cast most recently. A separate split opening assigns five votes to each side and two blanks. The group reaches a **hit** when all twelve simultaneously name one target. We continue to update through turn 240.

An actor sees four current positions of others. Each contributes +1.75 for Alex, −1.75 for Casey or zero for an abstention, so the largest lead is seven. The actor also receives a fresh private signal correlated with a shared latent side. The five response rules, common scaling and random ballot law carry over from C3e. We keep the rules fixed across schedules. The comparison measures how people could respond to *seeing* votes at different times. A person can ignore a visible vote or change sides.

A lag of one displays the most recent vote. A lag of three means two other people have acted in between. Each of the following schedules shows each vote four times if followed long enough. All lags are between one and eleven, so a visible position cannot be stale or the actor's own. Overlap counts the **same posted positions**, including abstentions, between adjacent turns. Two people making identical accusations are still two distinct positions.

| Panel | Ages in turns | Mean age | Positions shared with preceding panel |
| --- | --- | ---: | ---: |
| F0, fast | 1, 4, 6, 9 | 5 | 0 |
| F2, fast | 1, 2, 8, 9 | 5 | 2 |
| D0, delayed | 3, 6, 8, 11 | 7 | 0 |
| D2, delayed | 3, 4, 10, 11 | 7 | 2 |
| F3, newest window | 1, 2, 3, 4 | 2.5 | 3 |
| D3, delayed window | 3, 4, 5, 6 | 4.5 | 3 |

In the first four rows, changing speed shifts **all four** appearances by two turns. Changing overlap holds the first, mean and last ages fixed. It also changes the spacing of the two middle appearances. For example, F2 shows a vote on two successive turns, leaves a long gap, then shows it on two successive turns again. F0 spaces the same four appearances apart.

The second construction checks that result using two templates, P = (1, 2, 3, 4) and Q = (1, 6, 7, 8). Alternation uses PQPQ, blocks use PPQQ. FA and FB start showing new votes on the next turn. DA and DB delay the respective schedules by two turns, shifting the template sequence too. Each template appears on 120 of 240 turns. Blocking raises the mean overlap per cycle from 0.5 to 1.5 with exactly the same distribution of ages. It also changes longer patterns of repetition. The two constructions vary overlap by different amounts.

## The main comparison

Changes in hit probability below are percentage points. The primary opening starts with one Alex. Higher overlap means two shared positions on the fixed schedules and blocks on the rotating schedules. The simple effects compare speed at each overlap level and overlap at each speed. The interaction is the speed effect at higher overlap minus the speed effect at lower overlap.

| Effect | Primary fixed | Primary rotating | Split fixed | Split rotating |
| --- | ---: | ---: | ---: | ---: |
| Speed at lower overlap | 9.108 | 7.618 | 9.250 | 7.717 |
| Speed at higher overlap | 7.878 | 7.443 | 7.827 | 7.671 |
| Overlap at fast speed | −0.608 | −0.162 | −0.682 | −0.201 |
| Overlap at delayed speed | 0.621 | 0.013 | 0.741 | −0.155 |
| Mean speed effect | 8.493 | 7.531 | 8.539 | 7.694 |
| Mean overlap effect | 0.007 | −0.074 | 0.029 | −0.178 |
| Interaction | −1.229 | −0.176 | −1.423 | −0.046 |
| Speed less absolute overlap | 8.486 | 7.456 | 8.510 | 7.516 |

Speed increased hits at both overlap levels. The overlap estimate was slightly negative with fast transmission and slightly positive after the delay. These small effects partly cancel. Neither the near-zero average nor the experiment's two schedules establish that repetition is irrelevant in general.

The main prediction L156 required the speed effect to exceed the **absolute** overlap effect by at least five points. That difference equals the smaller of F2 minus D0 and F0 minus D2. Both simultaneous lower bounds exceed five. With the divided opening, L162 passed the same test. On the rotating panels the mean speed estimate stayed positive at 7.53 points. Its lower endpoint of 4.736 fell short of the separate five-point criterion for L160.

## What remains of the original gap?

Showing the newest four yielded 34.89% hits, against 22.89% for S, a fresh uniform sample of four. D3, the delayed window with the same three shared positions, yielded 27.56%. On the primary opening the **11.997-point** difference breaks into a **7.327-point** window shift and a **4.670-point** residual. The split opening gives 11.903, 7.329 and 4.574 points respectively.

The two comparisons use different schedules. The main speed estimate of 8.493 points uses the zero- and two-overlap schedules. It is not a component of the 11.997-point window contrast. Changing from D3 to S also changes the age distribution, the chance of seeing a particular vote, and how often it is repeated. The interval for D3 minus S excludes zero and extends beyond five points. The registered equivalence test remains open.

### Exposure checks

We counted the first appearance and total appearances of every new vote cast on turns 1 through 229, giving each vote eleven subsequent visits. That is 3,751,936 votes per opening per schedule, counted once across the rules sharing the same panels. Every controlled vote appeared exactly four times, first at lag one or three as assigned. The schedules have no duplicate positions and no self-exposure. The horizon still gives the last eleven new votes less time to affect the group.

In the primary random panel, 25,667 votes (0.68%) were never shown and 914,399 (24.37%) appeared exactly four times. The mean was 4.000 appearances to three decimals. Its mean adjacent overlap was 1.321 over 239 transitions per group. Actual mean overlap on the primary rotating panels rounded to 0.500 for alternation and 1.500 for blocks. The [schedule histograms](../c3f/results.json) report both openings, including the less common cases.

## Which responses drive the difference?

Each primary response column below gives the share of 16,384 paths reaching unanimity. The last two columns give each of the five rules equal weight. The no-influence control O ran once per opening. It recorded one hit in the primary opening and two in the split opening out of 16,384 each.

| Panel | Sign U | Diminishing W | Linear R | Convex V | Threshold T | Primary mean | Split mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F0 | 1.03% | 6.05% | 26.14% | 92.51% | 3.09% | 25.76% | 25.80% |
| F2 | 1.06% | 5.62% | 24.55% | 91.33% | 3.22% | 25.16% | 25.12% |
| D0 | 0.57% | 2.78% | 11.71% | 66.67% | 1.55% | 16.66% | 16.55% |
| D2 | 0.74% | 3.09% | 12.42% | 68.49% | 1.65% | 17.28% | 17.29% |
| F3 | 1.23% | 11.03% | 56.80% | 100.00% | 5.38% | 34.89% | 34.83% |
| D3 | 0.86% | 6.32% | 31.34% | 96.45% | 2.83% | 27.56% | 27.50% |
| S | 0.88% | 4.43% | 19.96% | 86.91% | 2.26% | 22.89% | 22.93% |
| FA | 1.02% | 7.24% | 34.83% | 98.26% | 3.47% | 28.96% | 28.91% |
| FB | 0.94% | 6.98% | 34.27% | 98.27% | 3.55% | 28.80% | 28.71% |
| DA | 0.74% | 4.03% | 18.21% | 81.78% | 1.95% | 21.35% | 21.19% |
| DB | 0.70% | 4.12% | 18.14% | 81.98% | 1.86% | 21.36% | 21.04% |

The same recency advantage can have different sources across rules. The following primary differences are in percentage points. The first two columns use the fixed factorial. The last two compare the two consecutive windows and the random sample.

| Response | Speed | Overlap | F3 minus D3 | D3 minus S |
| --- | ---: | ---: | ---: | ---: |
| U | 0.39 | 0.10 | 0.37 | −0.02 |
| W | 2.90 | −0.06 | 4.71 | 1.90 |
| R | 13.28 | −0.44 | 25.46 | 11.37 |
| V | 24.34 | 0.32 | 3.55 | 9.54 |
| T | 1.56 | 0.11 | 2.55 | 0.56 |

Under the linear rule, shifting the consecutive window earlier raised the hit rate by 25.46 points. Under convex reinforcement both consecutive windows already exceeded 96%, leaving little room for another gain. On the fixed grid the convex rule instead had the largest speed effect at 24.34 points. The linear speed effect on that grid was the only individual rule comparison with its own registered decision, L163.

## Registered decisions

Each opening has 16,384 independent group indices. Ballot draws are shared across schedules within a rule. Each index contributes equally after averaging the five rules unless stated. The 15 two-sided Hoeffding intervals use Bonferroni adjustment for at least 95% simultaneous coverage. They describe simulation error under these choices. Most rows use percentage points. L164 uses updates. The graph shows the five separate comparisons of speed or overlap with a five-point minimum.

For a minimum, the lower bound must reach it to reproduce and the upper bound must fall short to refute. Equivalence requires the entire interval inside the closed band. An interval entirely beyond the band refutes it. Both diagonals must pass for L156 and L162. The smaller estimate gives the advantage reported above. All comparisons use unrounded values. Open means `stated` on the map.

| Claim | Comparison | Limit | Estimate | Simultaneous interval | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| L153 | Newest four vs random | ≥8 | 11.997 | 9.203 to 14.791 | reproduced |
| L154 | Speed | ≥5 | 8.493 | 5.699 to 11.287 | reproduced |
| L155 | Overlap | ≥5 | 0.007 | −2.788 to 2.801 | refuted |
| L156 | F2 − D0 | ≥5 | 8.500 | 5.705 to 11.294 | reproduced |
|  | F0 − D2 | ≥5 | 8.486 | 5.692 to 11.281 |  |
| L157 | Interaction | ±10 | −1.229 | −6.818 to 4.360 | reproduced |
| L158 | F3 − D3 | ≥5 | 7.327 | 4.532 to 10.121 | open |
| L159 | D3 − S | ±5 | 4.670 | 1.876 to 7.465 | open |
| L160 | Speed, rotating | ≥5 | 7.531 | 4.736 to 10.325 | open |
| L161 | Blocks vs alternation | ≥5 | −0.074 | −2.869 to 2.720 | refuted |
| L162 | F2 − D0, split | ≥5 | 8.568 | 5.774 to 11.363 | reproduced |
|  | F0 − D2, split | ≥5 | 8.510 | 5.715 to 11.304 |  |
| L163 | Speed, linear only | ≥10 | 13.278 | 10.484 to 16.073 | reproduced |
| L164 | Time saved, updates | ≥12 | 15.502 | 8.795 to 22.209 | open |
| L165 | Speed, sustained | ≥5 | 5.269 | 2.474 to 8.063 | open |

The two refutations concern predicted increases of at least five points from greater overlap. Four open comparisons have positive lower bounds yet fall short of their minima. The remaining open claim, L159, concerns equivalence. The interaction falls inside the specified ten-point band. It could still be appreciable at a smaller scale or within a particular rule. Unregistered breakdowns are descriptive.

## Reaching and keeping unanimity

The following primary counts pool 81,920 rule-by-group observations per panel. The same index appears in five rules. A hit by turn 12 can break before that round ends. Sustained means any hit followed by twelve more updates with the same unanimous side. Terminal refers only to turn 240. Alex and Casey indicate the first unanimous target. Capped time averages the first hit time with misses scored as 241.

| Panel | Hits | By 12 | Sustained | Terminal | Alex | Casey | Capped time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F0 | 21,106 | 112 | 12,691 | 4,286 | 11,141 | 9,965 | 204.66 |
| F2 | 20,608 | 124 | 12,418 | 4,020 | 10,885 | 9,723 | 205.57 |
| D0 | 13,645 | 20 | 7,991 | 2,637 | 7,140 | 6,505 | 221.02 |
| D2 | 14,154 | 21 | 8,486 | 2,878 | 7,424 | 6,730 | 220.21 |
| F3 | 28,579 | 1,606 | 16,443 | 6,708 | 16,098 | 12,481 | 180.45 |
| D3 | 22,577 | 138 | 13,907 | 4,658 | 12,003 | 10,574 | 199.50 |
| S | 18,751 | 46 | 11,525 | 3,874 | 9,847 | 8,904 | 210.14 |
| FA | 23,727 | 230 | 14,571 | 4,933 | 12,730 | 10,997 | 195.83 |
| FB | 23,594 | 256 | 14,534 | 4,796 | 12,681 | 10,913 | 196.29 |
| DA | 17,486 | 33 | 10,570 | 3,489 | 9,145 | 8,341 | 213.24 |
| DB | 17,497 | 31 | 10,685 | 3,549 | 9,221 | 8,276 | 213.13 |

On the fixed schedules, earlier transmission saved an estimated 15.50 updates on the capped measure. It also increased sustained agreement by 5.27 points. The intervals leave the one-round and five-point minima open. The time measure can improve through fewer misses as well as earlier agreement among groups that hit.

At a unanimous state, all four visible positions must already agree because each person is represented only by their current position. Conditional on the same response rule, unanimous side and latent sign, the chance of holding for twelve more turns is p¹² under every schedule. Here p averages the one-step probability of confirming that side over a fresh signal. This is an analytic control checked numerically. Observed sustained rates can differ because groups reach unanimity at different times, with different targets and different opportunities for recovery.

## Three exploratory analyses after review

These [follow-ups](../c3f/followups.json) use the fixed F0, F2, D0 and D2 paths. The registered decisions above stay fixed.

**How much does a small average hide?** Moving from zero to two shared positions changed whether the group ever reached unanimity in 15,711 of 163,840 primary comparisons (9.59%). A gain is a miss that became a hit using the same draws. The split opening also had 9.59% discordance (7,882 gains and 7,834 losses).

| Primary timing | Paired comparisons | Gains | Losses | Changed | Net points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fast | 81,920 | 3,184 | 3,682 | 8.38% | −0.608 |
| Delayed | 81,920 | 4,677 | 4,168 | 10.80% | +0.621 |
| Both | 163,840 | 7,861 | 7,850 | 9.59% | +0.007 |

Each index contributes five rules at two delays. The ten comparisons share randomness. The switch rate depends on the pairing and describes simulated group paths. It cannot estimate the share of people affected by overlap.

**Which rules carry the speed effect?** In the primary opening, linear and convex responses supply 88.59% of the equal-weight difference. Removing V and reweighting the remaining four equally gives 4.53 points, below the five-point benchmark. The split values are 89.07% and 4.64 points. Changing the mix changes the question L154 answers.

| Earlier display gain in points | U | W | R | V | T |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary | 0.39 | 2.90 | 13.28 | 24.34 | 1.56 |
| Split | 0.36 | 2.76 | 13.90 | 24.12 | 1.54 |

**When does the gap emerge?** The difference in cumulative first hits grows after the first circuit and changes little from 180 to 240. The archive says nothing about convergence beyond update 240.

| Earlier display gain in points by update | 12 | 60 | 120 | 180 | 240 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary | 0.12 | 5.14 | 7.94 | 8.58 | 8.49 |
| Split | 0.14 | 5.27 | 8.04 | 8.62 | 8.54 |

## Interpretation and limits

The result favors earlier visibility on the tested schedules. It does not identify a single causal step. Delaying all four appearances moves both first exposure and reinforcement. A useful next experiment for [#66](https://github.com/weklund/mimetic-lab/issues/66) would move the first appearance alone and then move the repeat appearances alone while tracking the resulting overlap and spacing.

The lab assigns the delay, repeated positions, signal law and five responses. These are choices about a model of transmission. There is no modeled origin of rivalry, collective act at unanimity, expulsion or subsequent peace. This study cannot establish how people behave or settle G4. [L130](../../lean/SackTheorem/AccumulatingCrowd.lean) applies to a separate deterministic choice rule.

## Reproduction

Use Python 3.12 and the [pinned packages](../e2/requirements.txt). Run at the repository root.

```sh
python -m unittest eval.c3f.test_c3f -v
python -m eval.c3f --replay
python -m eval.c3f.audit
python -m eval.c3f.illustrate --check
python -m eval.c3f.followups --check
```

[Primary archive](../c3f/primary.bin.gz) · [Split archive](../c3f/split.bin.gz) · [Trajectories](../c3f/trajectories.csv) · [Counts, hashes and decisions](../c3f/results.json)

Each gzip archive begins with a 16,384 by 12 row-major matrix of signed opening bytes, one unsigned phase byte per index, then a 16,384 by 240 row-major matrix of little-endian unsigned 16-bit sample indices. Each index selects one of the 330 lexicographic combinations of four positions from the other eleven, oldest first. For each of the 56 cells in [registered order](c3f-design.md#feasibility-draws-and-archive), 16,384 rows of 48 bytes store the 240 ballots. The earliest of five base-three digits per byte is least significant. Zero denotes abstention, one Alex and two Casey. Schedule arrays use their numeric index for age, overlap, first appearance or number of appearances. Index zero for first appearance means never shown.

Replay regenerates all draws and compares uncompressed bytes, totals and curves. The [independent recount](../c3f/audit.py) uses dates of posts, explicit voter rosters and scalar queues. It checks every outcome, all 26,880 trajectory rows, the schedule distributions and all 15 intervals. It verifies one full path per phase in each cell, 107,520 scalar choices. The archive format and scalar response arithmetic reuse the C3e convention. A preflight test incorrectly assumed that the starting lead would force the first convex vote at a chosen draw. We replaced that fixture with controlled preceding votes to check late indexing before sampling. No registered rule or decision changed.

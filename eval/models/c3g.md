# C3g · First Exposure versus Repeated Reinforcement

[Milestone 25](https://github.com/weklund/mimetic-lab/milestone/25) · [Preregistration](c3g-design.md) · [Published design and claims](https://github.com/weklund/mimetic-lab/commit/cfa74175c62633ff085bc2238d218aef6bece526) · [Claim map](../../claims/claims.yaml) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66)

**Moving three later displays earlier helped most under linear and convex responses. The size of that advantage depended on how much time each intervention saved.** With a two-turn shift per display, advancing repeats beat advancing the first display by 5.38 percentage points under linear response and 13.04 under convex response. With three turns saved in total on each side, those gaps were 0.72 and 2.11 points. Of these two families, only the linear gap in that second comparison was demonstrably within five points of zero.

![Earlier repeats minus earlier first display for five response families, with paired intervals under a two-turn shift per display and equal total advancement.](../c3g/reinforcement.svg)

## What changed for a voter?

At turn 30 a voter names Alex. In one schedule the next voter sees the post immediately, followed by voters at turns 35, 36 and 39. Delaying the first display moves only turn 31 to 33. Delaying the repeats instead moves 35, 36 and 39 to 37, 38 and 41. The later voters can change their ballots and in turn influence others.

Four **different** people see the post. Reinforcement here means recirculation across a group. No voter sees the same post twice, remembers earlier displays or assigns it extra weight. The model can circulate a blank or an opposing vote too. This schedule measures when a post reaches different voters. It models neither reciprocal intensification of desire through imitation nor the accumulating weight of a growing crowd.

The [C3f follow-ups](c3f.md#three-exploratory-analyses-after-review) pointed to linear R and convex V. We kept twelve voters, four visible positions, total weight seven and the same signal and ballot laws. We drew new groups and changed when each position appeared. The target event is the first time **all twelve name the same external target** within 240 updates. Everyone continues voting. The primary start has one vote for Alex and eleven blanks. The split start has five votes on each side and two blanks.

## How the families differ

The two effects below each average over both settings of the other timing choice. Each entry is a change in hit probability in percentage points on the primary grid P and primary opening.

| Response to the visible lead | Earlier first display A | Earlier repeats B | Difference B − A |
| --- | ---: | ---: | ---: |
| U · Sign only | 0.21 | 0.11 | −0.10 |
| W · Square root | 0.95 | 1.49 | 0.54 |
| R · Linear | 3.58 | 8.96 | 5.38 |
| V · Quadratic | 6.17 | 19.20 | 13.04 |
| T · Threshold | 0.58 | 0.75 | 0.17 |

**Linear.** Earlier repeats clear the five-point minimum, with a simultaneous interval of [5.70, 12.22]. Their advantage over an earlier first display is positive [2.12, 8.64]. Its lower endpoint falls short of five. L173 therefore reproduces and L178 stays open. The split opening also gives a positive relative advantage whose interval crosses five (L183).

**Convex.** With only the first display early, 11,644 of 16,384 groups hit unanimity. With only repeats early, 13,780 do. The difference is 13.04 points [9.78, 16.30]. The split start gives 13.42 [10.16, 16.68]. Both clear five. The first display also has a positive effect at 6.17 [2.91, 9.43], leaving its own five-point prediction open.

**Sign, diminishing and threshold.** All six primary intervals for the two individual effects exclude a five-point gain. The relative effects fall inside the equivalence band for both starts. These decisions allow smaller timing effects. Sign saturates at any nonzero lead, square root grows more slowly than linear, and threshold changes only at a cutoff. The lab assigned these response functions.

## What survives the alternative schedules?

- **Matched total advancement (M).** P moves the debut two turns or the repeats six turns in total. M moves the debut three turns or each repeat one. In M the two mixed panels both have mean age 6.5 turns. The linear gap is 0.72 [−2.54, 3.98], inside the equivalence band. The convex gap is 2.11 [−1.15, 5.36]. Its upper limit still permits a meaningful repeat advantage. The split M diagnostic is similar at 1.89 [−1.37, 5.14].
- **Strong effects can coexist with a small gap.** On M under convex response, advancing the first display adds 8.36 points and advancing repeats adds 10.46. Under sign response those gains are 0.25 and 0.08. A small difference between the two levers says little about their absolute strength.
- **Clustered repeats (C).** Moving three consecutive repeats gives relative advantages of 9.17 points for linear and 14.60 for convex response on the primary opening. For linear response the C interval clears five. C is a planned diagnostic and cannot replace the P decision.
- **Interaction.** Every interval for the difference of simple effects includes zero. The 6.52-point half-width leaves room for interactions. This cannot establish additivity.

Adjacent turns share one post on P and M and two on C. The [panel census](../c3g/panels.csv) verifies all 2,880 panels across twelve schedules, including the 239 adjacent pairs per schedule. Each post at dates 1 through 229 reaches four different other voters. The opening and final eleven turns retain their boundary effects. Changing the timing also changes gaps between displays and the identity of each recipient. P and M differ in more than total advancement. The smaller observed gap on M is consistent with an age effect. It cannot identify how much of the gap came from age alone.

## Reaching unanimity and keeping it

The no-influence control hit zero times on the primary opening and once on the split opening in 16,384 groups each. In the primary P schedule with both factors early, 3,776 linear groups hit at least once, 127 achieved a hit followed by twelve further unanimous updates, and 73 were unanimous at 240. The corresponding convex counts are 14,700, 12,037 and 4,021. These are different outcomes.

While a group is unanimous, every panel shows four matching votes. Conditional on the rule, target and latent sign, the probability of another twelve uninterrupted confirmations is the same across schedules. For a target aligned with the latent sign this is 3.06% under R and 54.80% under V. The check conditions on the group already being unanimous. Schedules can still change which groups get there and how soon.

## Registered results

**14 reproduced, 6 refuted, 5 unresolved.** Nine reproductions concern equivalence under U, W and T. Unanimity is rare there and both effects are small on the absolute scale. These nine results provide limited evidence about the relative importance of timing when unanimity is common. L168, L169, L178, L183 and L189 stay stated. All 204 earlier claims and their statuses are unchanged. These are simulation results about assigned schedules. They supply no human evidence for repeated persuasion, rivalry or scapegoating. No Girard claim changes. [L130](../../lean/SackTheorem/AccumulatingCrowd.lean) concerns a different deterministic rule.

Every cell has 16,384 indices. The same index shares signals across schedules and, within a rule, the same ballot draws. The 95% simultaneous Hoeffding intervals cover all 150 comparisons with a Bonferroni correction. Their half-widths are 3.259 points for A, B, D and J, and 6.518 for I. They quantify Monte Carlo uncertainty conditional on this world. A minimum requires the entire interval to reach the mark. Equivalence requires the interval to fit inside [−5, 5]. Calculations use full precision.

The schedule tables give hit percentages in the first four columns and effects in percentage points thereafter. E means early and L late, first letter for debut and second for repeats. A and B advance the debut and repeats respectively. D = B − A = LE − EL. J = EE − LL advances both. I = EE − LE − EL + LL measures how the debut effect changes when repeats move earlier. [All limits, counts and archive hashes](../c3g/results.json) include the unscored diagnostics.

<!-- C3g tables -->

### Decisions for L166 through L190

The last column uses the claim map vocabulary. A stated result remains unresolved. All estimates and limits are percentage points, rounded only for display.

| Claim | Opening | Grid | Rule | Effect | Criterion | Estimate | Simultaneous 95% interval | Status |
| --- | --- | --- | --- | --- | --- | ---: | ---: | --- |
| L166 | primary | P | U | A | ≥ 5 | 0.21 | [−3.05, 3.47] | refuted |
| L167 | primary | P | W | A | ≥ 5 | 0.95 | [−2.31, 4.21] | refuted |
| L168 | primary | P | R | A | ≥ 5 | 3.58 | [0.32, 6.84] | stated |
| L169 | primary | P | V | A | ≥ 5 | 6.17 | [2.91, 9.43] | stated |
| L170 | primary | P | T | A | ≥ 5 | 0.58 | [−2.68, 3.84] | refuted |
| L171 | primary | P | U | B | ≥ 5 | 0.11 | [−3.15, 3.37] | refuted |
| L172 | primary | P | W | B | ≥ 5 | 1.49 | [−1.77, 4.75] | refuted |
| L173 | primary | P | R | B | ≥ 5 | 8.96 | [5.70, 12.22] | reproduced |
| L174 | primary | P | V | B | ≥ 5 | 19.20 | [15.95, 22.46] | reproduced |
| L175 | primary | P | T | B | ≥ 5 | 0.75 | [−2.50, 4.01] | refuted |
| L176 | primary | P | U | D | ±5 | −0.10 | [−3.36, 3.16] | reproduced |
| L177 | primary | P | W | D | ±5 | 0.54 | [−2.72, 3.80] | reproduced |
| L178 | primary | P | R | D | ≥ 5 | 5.38 | [2.12, 8.64] | stated |
| L179 | primary | P | V | D | ≥ 5 | 13.04 | [9.78, 16.30] | reproduced |
| L180 | primary | P | T | D | ±5 | 0.17 | [−3.09, 3.43] | reproduced |
| L181 | split | P | U | D | ±5 | −0.01 | [−3.26, 3.25] | reproduced |
| L182 | split | P | W | D | ±5 | 0.35 | [−2.90, 3.61] | reproduced |
| L183 | split | P | R | D | ≥ 5 | 5.05 | [1.79, 8.31] | stated |
| L184 | split | P | V | D | ≥ 5 | 13.42 | [10.16, 16.68] | reproduced |
| L185 | split | P | T | D | ±5 | 0.17 | [−3.09, 3.43] | reproduced |
| L186 | primary | M | U | D | ±5 | −0.16 | [−3.42, 3.09] | reproduced |
| L187 | primary | M | W | D | ±5 | 0.01 | [−3.25, 3.27] | reproduced |
| L188 | primary | M | R | D | ±5 | 0.72 | [−2.54, 3.98] | reproduced |
| L189 | primary | M | V | D | ±5 | 2.11 | [−1.15, 5.36] | stated |
| L190 | primary | M | T | D | ±5 | −0.12 | [−3.37, 3.14] | reproduced |

### Primary opening by schedule

| Grid | Rule | EE % | EL % | LE % | LL % | A | B | D | J | I |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P | U | 1.01 | 0.84 | 0.74 | 0.68 | 0.21 | 0.11 | −0.10 | 0.32 | 0.10 |
| P | W | 5.19 | 3.46 | 4.00 | 2.75 | 0.95 | 1.49 | 0.54 | 2.44 | 0.48 |
| P | R | 23.05 | 13.31 | 18.70 | 10.50 | 3.58 | 8.96 | 5.38 | 12.54 | 1.54 |
| P | V | 89.72 | 71.07 | 84.11 | 64.35 | 6.17 | 19.20 | 13.04 | 25.37 | −1.10 |
| P | T | 2.62 | 1.70 | 1.87 | 1.29 | 0.58 | 0.75 | 0.17 | 1.34 | 0.35 |
| C | U | 1.01 | 0.72 | 0.86 | 0.71 | 0.08 | 0.22 | 0.14 | 0.30 | 0.13 |
| C | W | 5.76 | 3.65 | 5.04 | 3.52 | 0.42 | 1.82 | 1.39 | 2.24 | 0.59 |
| C | R | 26.10 | 14.58 | 23.75 | 14.00 | 1.46 | 10.64 | 9.17 | 12.10 | 1.78 |
| C | V | 93.85 | 76.50 | 91.10 | 72.57 | 3.34 | 17.94 | 14.60 | 21.28 | −1.18 |
| C | T | 2.67 | 1.69 | 2.05 | 1.46 | 0.42 | 0.78 | 0.36 | 1.20 | 0.39 |
| M | U | 0.98 | 0.90 | 0.74 | 0.65 | 0.25 | 0.08 | −0.16 | 0.33 | −0.02 |
| M | W | 4.53 | 3.64 | 3.65 | 2.80 | 0.86 | 0.87 | 0.01 | 1.73 | 0.04 |
| M | R | 18.70 | 14.29 | 15.01 | 11.31 | 3.34 | 4.06 | 0.72 | 7.39 | 0.71 |
| M | V | 84.38 | 74.10 | 76.20 | 65.56 | 8.36 | 10.46 | 2.11 | 18.82 | −0.37 |
| M | T | 2.11 | 1.64 | 1.52 | 1.21 | 0.51 | 0.39 | −0.12 | 0.90 | 0.17 |

### Split opening by schedule

| Grid | Rule | EE % | EL % | LE % | LL % | A | B | D | J | I |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P | U | 1.04 | 0.87 | 0.86 | 0.62 | 0.21 | 0.20 | −0.01 | 0.42 | −0.07 |
| P | W | 5.21 | 3.41 | 3.77 | 2.54 | 1.16 | 1.51 | 0.35 | 2.67 | 0.57 |
| P | R | 23.18 | 13.17 | 18.22 | 10.42 | 3.85 | 8.90 | 5.05 | 12.76 | 2.20 |
| P | V | 90.06 | 70.89 | 84.31 | 64.79 | 5.92 | 19.34 | 13.42 | 25.26 | −0.34 |
| P | T | 2.64 | 1.85 | 2.02 | 1.44 | 0.52 | 0.69 | 0.17 | 1.20 | 0.21 |
| C | U | 0.97 | 0.81 | 0.92 | 0.76 | 0.05 | 0.16 | 0.12 | 0.21 | 0.01 |
| C | W | 5.35 | 3.33 | 5.04 | 3.49 | 0.07 | 1.78 | 1.71 | 1.86 | 0.48 |
| C | R | 25.97 | 14.73 | 23.74 | 13.62 | 1.68 | 10.68 | 9.00 | 12.35 | 1.12 |
| C | V | 93.88 | 75.96 | 90.40 | 72.94 | 3.25 | 17.69 | 14.44 | 20.94 | 0.46 |
| C | T | 2.92 | 1.89 | 2.46 | 1.71 | 0.32 | 0.89 | 0.57 | 1.21 | 0.28 |
| M | U | 0.87 | 0.86 | 0.73 | 0.65 | 0.17 | 0.05 | −0.13 | 0.22 | −0.07 |
| M | W | 4.48 | 3.58 | 3.39 | 2.62 | 1.03 | 0.84 | −0.19 | 1.86 | 0.12 |
| M | R | 18.79 | 14.45 | 15.31 | 11.34 | 3.30 | 4.15 | 0.85 | 7.45 | 0.37 |
| M | V | 84.31 | 74.44 | 76.32 | 65.78 | 8.32 | 10.21 | 1.89 | 18.52 | −0.67 |
| M | T | 2.34 | 1.86 | 1.74 | 1.28 | 0.59 | 0.47 | −0.12 | 1.06 | 0.03 |

<!-- End C3g tables -->

## Three exploratory analyses after review

The [recount](../c3g/followups.py) uses only the registered ballots. [Complete results](../c3g/followups.json) include both openings and all five rules. These descriptions add no tests or new verdicts.

### When a small absolute gain doubles a rare event

On P in the primary opening, advancing **all four** appearances (LL to EE) gives the following changes in 16,384 groups per arm. This is J. The nine equivalence claims concern D, the difference between the two interventions.

| Response | Late hits | Early hits | Absolute gain in points | Gain relative to late |
| --- | ---: | ---: | ---: | ---: |
| Sign | 112 (0.68%) | 165 (1.01%) | 0.32 | 47.3% |
| Diminishing | 450 (2.75%) | 850 (5.19%) | 2.44 | 88.9% |
| Threshold | 211 (1.29%) | 430 (2.62%) | 1.34 | 103.8% |

Small denominators magnify relative gains. Rarity alone does not guarantee equivalence. With a 3.259-point half-width, the absolute estimate of D must be at most 1.741 points to put its interval inside the five-point band. Across those nine claims the largest observed absolute gap was 0.537 points.

### Which groups switch under equal total advancement?

Compare MEL (first early) to MLE (repeats early) with the same private and ballot draws. A gain is a miss that becomes a hit. A loss is the reverse. The percentage changed counts both directions.

| Opening | Rule | Gains | Losses | Changed | Net points |
| --- | --- | ---: | ---: | ---: | ---: |
| Primary | R | 1,427 | 1,309 | 16.70% | 0.72 |
| Primary | V | 2,596 | 2,251 | 29.58% | 2.11 |
| Split | R | 1,455 | 1,315 | 16.91% | 0.85 |
| Split | V | 2,572 | 2,263 | 29.51% | 1.89 |

Similar group averages can coexist with many changes. These switch rates depend on the shared draws and describe simulated paths. They cannot estimate a fraction of people affected.

### Other schedules with equal mean age and overlap

Of all pairs among the twelve schedules, exactly two more share both mean age and adjacent overlap. The table shows changes from the first schedule to the second. Each pair shares one post between adjacent panels.

| Pair | Mean age | Rule | Primary net points | Primary changed | Split net points | Split changed |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| PLE → MEE | 5.75 | R | 0.006 | 18.11% | 0.574 | 18.23% |
| PLE → MEE | 5.75 | V | 0.269 | 21.69% | 0.000 | 21.81% |
| PLL → MLL | 7.25 | R | 0.806 | 12.55% | 0.922 | 12.49% |
| PLL → MLL | 7.25 | V | 1.208 | 33.68% | 0.989 | 34.20% |

In the split convex PLE → MEE comparison, 1,787 gains exactly cancel 1,787 losses. All three matched pairs change the first display date. To isolate spacing more closely, hold the first and final displays fixed along with mean age and adjacent overlap.

## Reproduction

Use Python 3.12 and the [pinned dependencies](../e2/requirements.txt) from the repository root.

```sh
python -m unittest eval.c3g.test_c3g -v
python -m eval.c3g --replay
python -m eval.c3g.audit
python -m eval.c3g.illustrate --check
python -m eval.c3g.followups --check
```

[Primary ballots](../c3g/primary.bin.gz) · [Split ballots](../c3g/split.bin.gz) · [Current and cumulative unanimity](../c3g/trajectories.csv) · [Implementation before sampling](https://github.com/weklund/mimetic-lab/commit/705696fa76fe374ef64f3a4a500b9dbed94d7e0b)

Both archives begin with the 16,384 by 12 signed opening bytes in row order. Each of 61 cells in [registered order](c3g-design.md#reproduction-protocol) then has 16,384 rows of 48 bytes. Five ballots per byte are base-three digits, earliest least significant, with 0 blank, 1 Alex and 2 Casey. Hashes cover uncompressed bytes. The panel CSV lists post dates in display order, total age and the intersection size with the previous panel, blank for the first turn.

Replay compares all bytes, schedules, curves and summaries. The [independent audit](../c3g/audit.py) transcribes the registered schedules separately, checks every archived vote against cutoffs derived from scalar response weights, reconstructs each roster, and recomputes all 150 intervals and 25 decisions from cell counts. It reuses the C3e audit reader and response formula and C3f audit roster and survival routines. In preflight a fixed draw of 0.4 at signal +1 and zero pressure selected Casey. We corrected the fixture that expected a blank before sampling. No registered choice or threshold changed.

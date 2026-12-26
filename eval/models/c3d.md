# C3d · The Accumulating Crowd

[Milestone 22](https://github.com/weklund/mimetic-lab/milestone/22) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66) · [Preregistration](c3d-design.md) · [Claim map](../../claims/claims.yaml) · [Results](../c3d/results.json)

**A crowd can reach unanimity repeatedly and still be divided when we look.** Under linear pressure and full memory, 98.28% of groups reached unanimity at least once. Only 15.76% were unanimous at the last update. With convex pressure those figures were 100% and 99.73%.

The size of the effect depends heavily on how pressure scales. Giving everyone access to all eleven other positions raised the average chance of ever reaching unanimity by **41.96 percentage points** compared with seeing only the four most recent. Recalibrating the same rules across the full range of possible leads reduced the gain to **0.90 points**. That refutes the registered five-point minimum for L139. The large effect needs more than a longer memory.

[The design and claims](https://github.com/weklund/mimetic-lab/commit/3a4eca719da9423688ef9fd1c6e2b5894ca32bec) preceded the [proof and implementation](https://github.com/weklund/mimetic-lab/commit/19705f740a10de548d3088bc86a4ef2f73bb03be) and [archived run](https://github.com/weklund/mimetic-lab/commit/a171856b76fc56e7dcaac9bd27f0ee13e9b2d1d6). L130 is proved in Lean. Nine simulation claims reproduced under the lab's decision rule. One was refuted. All previous claims retain their status.

## The experiment

[C3c](c3c.md) watched twelve new voters, with a four-position memory and no revisions. Here the same twelve people get twenty turns each. They name Alex, name Casey or abstain. The targets are outside the voting group. One person initially names Alex and acts last in the first round. Everyone can change their mind. Only the latest position of each other person counts. Every visit brings a fresh private signal correlated with one common, unobserved side.

Rolling memory retains four positions. Fading memory weights the newest position by one, the next by 0.8 and so on. Full memory counts all eleven others equally. The strength of the lead influences voting by five rules. U responds to the sign alone, W to the square root of the magnitude, R linearly, V quadratically and T only from three onward. O ignores the crowd. Each vote has a positive probability of naming either side or abstaining.

A hit requires all twelve current positions to name the same target. We keep watching. Sustained agreement requires twelve more updates on that side, starting at any hit. A terminal reading asks only about update 240. The frozen comparison uses the same group's positions at update 12.

## When support sustains itself

[L130](../../lean/SackTheorem/AccumulatingCrowd.lean) replaces the random ballot by a deterministic choice. Orient the proposed target as positive. The actor chooses the sign of their private input plus pressure from the **net** lead among all other current positions. A tie means abstention.

Suppose private inputs lie between −1 and 1. From some integer lead k onward let pressure strictly exceed 1. A total lead of **k + 1** guarantees every actor sees at least k, even after subtracting their own supporting vote. Every subsequent update chooses the focal side. The net lead never falls and current supporters stay. As soon as everyone has had a turn, unanimity lasts forever. This applies to any finite population and any sequential order with that coverage.

At total k, a supporter sees k−1. If pressure there is at most 1, a private input of −1 makes that supporter abstain or defect. The lead falls below k. This explains the extra vote. It gives a way to break the guarantee below the bound without saying that every such crowd will fail.

For the primary curves the first integer k is 1 for U and W, 2 for R and 3 for V and T. For example, R needs a total net lead of three in the deterministic model. The five [axiom checks](../../lean/SackTheorem/AccumulatingCrowdAxiomAudit.lean) build with the root library. These proofs give no guarantee for a random ballot, a four-vote window or fading weights.

## Registered decisions

Each cell contains 8,192 groups. A comparison averages the five rules equally within each group index when no particular rule is named. We share openings and private signals within each setting and draw ballots independently by arm. The unit of uncertainty is the group index. The 48 cells give 393,216 paths with 94,371,840 updates. The simultaneous 95% Hoeffding intervals cover simulation error under the design. They use the full possible range even for zero counts. We compare unrounded bounds to the registered minima. Differences are in percentage points unless otherwise marked.

| ID | Quantity | Minimum | Estimate | Interval | Status |
| --- | --- | ---: | ---: | ---: | --- |
| L131 | Full over rolling, ever | 10 | 41.96 | 38.13 to 45.78 | reproduced |
| L132 | Full over fading, ever | 5 | 42.23 | 38.40 to 46.05 | reproduced |
| L133 | Revision over freezing, terminal | 10 | 22.78 | 18.95 to 26.60 | reproduced |
| L134 | Linear minus convex time, updates | 12 | 42.76 | 33.58 to 51.94 | reproduced |
| L135 | Convex over linear, sustained | 10 | 41.28 | 37.46 to 45.11 | reproduced |
| L136 | Convex over linear, accelerating finish | 5 | 20.15 | 16.33 to 23.98 | reproduced |
| L137 | Linear over O, sustained | 5 | 58.72 | 54.89 to 62.54 | reproduced |
| L138 | Split, full over rolling, ever | 10 | 41.73 | 37.91 to 45.56 | reproduced |
| L139 | Wide calibration, full over rolling, ever | 5 | 0.90 | −2.92 to 4.73 | refuted |
| L140 | Failed coalition then any hit, percent | 5 | 11.81 | 9.90 to 13.72 | reproduced |

The primary mean hit rates were 45.26% for full, 3.31% for rolling and 3.04% for fading. Mean terminal unanimity rose from 169 to 9,499 of 40,960 rule-by-group observations after allowing revision. That comparison includes additional time and fresh signals. The simultaneous intervals make no independence assumption about the five outcomes within a group index.

## Reaching agreement and holding it

![Cumulative and current unanimity for the convex, linear and diminishing rules under full memory](../c3d/crowd.svg)

Primary opening. The first three columns give hit probabilities. All columns after them use full memory. Capped time assigns 241 to misses. Hit-only time conditions on success, so the sets of groups differ. The control is run once and shown across the three memory columns for reference.

| Rule | Rolling | Fading | Full | Sustained | Terminal | Capped time | Hit-only time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Capped U | 1.11% | 1.25% | 1.23% | 0.00% | 0.02% | 239.65 | 131.47 |
| Diminishing W | 2.62% | 2.83% | 20.39% | 0.18% | 0.35% | 218.29 | 129.57 |
| Linear R | 4.36% | 4.13% | 98.28% | 58.72% | 15.76% | 75.10 | 72.20 |
| Convex V | 5.60% | 5.76% | 100.00% | 100.00% | 99.73% | 32.34 | 32.34 |
| Threshold T | 2.83% | 1.22% | 6.42% | 0.00% | 0.09% | 233.84 | 129.43 |
| No influence O | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 241.00 | undefined |

The primary contrast is concentrated in R and V. U barely changes and T has few hits. V saves 42.76 updates over R on the capped measure. Among those reaching unanimity the difference is 39.86 updates. A zero count in O is a finite observation. In the wide setting one of 8,192 O groups did reach unanimity.

| Rule | Ever | By 12 | At 12 | First hit by 228 | First hit broke | Sustained | First to four won | Accelerating |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| U | 101 | 1 | 1 | 96 | 96 | 0 | 72 | 22 |
| W | 1,670 | 7 | 5 | 1,582 | 1,568 | 15 | 1,068 | 140 |
| R | 8,051 | 40 | 32 | 8,018 | 6,053 | 4,810 | 6,368 | 1,078 |
| V | 8,192 | 129 | 129 | 8,192 | 28 | 8,192 | 6,809 | 2,729 |
| T | 526 | 2 | 2 | 497 | 497 | 0 | 346 | 73 |

Each row in this table and the failed-coalition table follows 8,192 full-memory groups with one initial supporter. The first hit broke within twelve further updates in 6,053 of 8,018 eligible R groups and 28 of 8,192 eligible V groups. Those 28 all later sustained agreement. Late first hits lack a complete follow-up round. In this model the group takes no collective action at unanimity. People keep casting noisy ballots. Breaks after agreement are a consequence of that choice and carry no prediction about Girard’s account of what follows unanimity.

An accelerating finish requires the first target to reach four supporters to win, taking fewer updates to go from eight to twelve than from four to eight. V achieved this in 2,729 of 8,192 groups and R in 1,078. Among groups finishing on the first side to four the denominators are 6,809 and 6,368 respectively. A steady sweep can miss this test. [L119](c3c.md) measured increases across three blocks of new voters. The two results concern different events.

## When the first coalition fails

| Rule | Failed | Returned | Redirected | Never unanimous after failure | Alex first | Casey first | Someone switched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| U | 8,155 | 61 | 22 | 8,072 | 54 | 47 | 8,192 |
| W | 7,872 | 959 | 392 | 6,521 | 905 | 765 | 8,192 |
| R | 3,047 | 2,245 | 663 | 139 | 5,020 | 3,031 | 8,005 |
| V | 70 | 67 | 3 | 0 | 5,011 | 3,181 | 6,324 |
| T | 8,086 | 315 | 111 | 7,660 | 278 | 248 | 8,192 |

We define a failed coalition as the first side to eight supporters falling to six or fewer before any hit. Pooling the five primary full-memory rules gives 27,230 failures in 40,960 observations (5 × 8,192). Of those failures 3,647 later converged on that side, 1,191 on the other, and 22,392 never reached unanimity. L140 counts both kinds of recovery over **all** observations, giving 4,838 of 40,960. V almost always avoided this particular failure. R supplied 2,908 of the recoveries. The last three columns cover all groups. Switching means someone named both targets during the path, even across abstentions.

## Which result survives a different scale?

The split opening assigns five votes to each side and two blanks. The wide setting restores the single opening and changes calibration. Each cell below gives the hit rate in 8,192 groups.

| Rule | Split rolling | Split fading | Split full | Wide rolling | Wide fading | Wide full |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| U | 1.32% | 1.35% | 1.15% | 1.27% | 1.26% | 1.34% |
| W | 2.54% | 3.02% | 20.47% | 0.39% | 0.48% | 1.81% |
| R | 4.09% | 4.44% | 98.06% | 0.10% | 0.06% | 1.44% |
| V | 5.83% | 5.59% | 100.00% | 0.02% | 0.01% | 0.63% |
| T | 2.87% | 0.95% | 5.64% | 0.73% | 0.46% | 1.81% |

Splitting the opening leaves the mean contrast nearly intact. Under wide calibration, full memory yields 576 hits in 40,960 observations (1.41%) and rolling yields 206 in 40,960 (0.50%), pooling five rules per arm. Hits are rare across both arms. Even the highest observed full-memory rate is only 1.81%. L139's upper bound of 4.73 points is below five. The interval includes zero. We can rule out the registered minimum under this design while leaving the sign unresolved.

**Why the scale matters.** L131, L132 and L138 change visibility and the total weight a crowd can exert together. The largest possible lead is four for rolling, about 4.57 for fading and eleven for full memory. The accumulated weight could itself drive recruitment. The original calibration sets root mean square pressure to two over leads one to four. A rolling panel cannot exceed four. Full memory can reach eleven. Extending the same quadratic curve to eleven gives a pressure of 25.72 on a private input of magnitude one. Matching strength over one to eleven lowers that pressure to 4.01. It also weakens responses at smaller leads in both arms. Wide calibration changes the scale throughout the path, so this comparison alone cannot isolate the effect of the largest doses.

### Exploratory calculation after scoring

[Conditional survival](../c3d/survival.csv) helps explain persistence. The calculation here applies only to **full memory**. At unanimity every next actor sees eleven supporters for as long as unanimity holds. Rolling memory would expose four, and fading memory would give the eleven a combined weight of about 4.57. Let p be the probability of choosing the unanimous side, averaging the two possible fresh private signals conditional on the latent side. The probability of surviving the next round is exactly p¹². The endpoints below give the cases of opposed and aligned latent sides. They are conditional probabilities, separate from the Monte Carlo intervals.

| Rule and scale | Pressure at eleven | Hold for another round if opposed | If aligned |
| --- | ---: | ---: | ---: |
| Linear, original | 8.03 | 18.76% | 26.04% |
| Convex, original | 25.72 | 99.62% | 99.70% |
| Linear, wide | 3.24 | 0.053% | 0.206% |
| Convex, wide | 4.01 | 0.245% | 0.742% |

This calculation starts at unanimity. It cannot explain how often a group first gets there. To separate visibility from accumulated weight, a next comparison could vary which positions are visible at a fixed pressure range, then change the pressure range at fixed visibility. A separate test could vary how often people can revise while holding the signal budget fixed.

## Scope and replay

This lab supplies the opening, the order, both targets, the common latent side and the five curves. The experiment addresses convergence under those choices. It provides no evidence that a real community uses one of these rules. Failed recruitment here involves no violence. The initial crisis, victim selection from within a community, expulsion and peace remain outside this experiment. G4 keeps its prior status.

Run from the repository root with Python 3.12 and the pinned [requirements](../e2/requirements.txt).

```sh
python -m unittest eval.c3d.test_c3d -v
python -m eval.c3d --replay
python -m eval.c3d.audit
python -m eval.c3d.illustrate --check
(cd lean && lake build)
```

The [archive](../c3d/positions.bin.gz) contains signed bytes in setting, arm, group, position order as specified in the [design](c3d-design.md). Each row begins with twelve starting positions followed by 240 ballots. A is +1, C is −1, zero is blank. The uncompressed SHA-256 is `a09c630de258efd96e1eb14825d2f13de5dd643b17ead4e95becd9f9858fd0c6`. The [trajectories](../c3d/trajectories.csv) give total standing positions per side, current unanimous groups and cumulative hits at each update. The [cell totals](../c3d/results.json) include the sum of capped times. To get hit-only mean time subtract 241 times the number of misses and divide by hits when positive.

Replay regenerates every ballot and compares the uncompressed bytes and both reports. The [independent audit](../c3d/audit.py) reconstructs the entire roster after each update, recounts all events and verifies all ten decisions and 11,520 trajectory rows. It also recomputes scalar choices for four groups in each cell, 46,080 updates. Tests include the feasibility examples, tie and threshold checks, broken and recovered unanimity, switching across abstentions, late hits and corrupted archives. The [figure and conditional calculation](../c3d/illustrate.py) use existing outputs and equations with no further draws.

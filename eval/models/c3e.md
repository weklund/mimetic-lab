# C3e · Visibility versus Accumulated Weight

[Milestone 23](https://github.com/weklund/mimetic-lab/milestone/23) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66) · [Preregistration](c3e-design.md) · [Claim map](../../claims/claims.yaml) · [Results](../c3e/results.json)

**Increasing the weight of a visible vote had the largest effect on whether these groups reached unanimity.** Even when people saw only four randomly selected positions, raising their total weight from four to eleven increased unanimity from 0.77% to 43.23%. Showing all eleven people at that higher weight brought the rate to 45.41%.

**Which four people appeared also mattered.** At weight seven, seeing the newest four yielded 34.97% unanimity, compared with 23.03% for a fresh random four. This difference was especially pronounced under linear reinforcement. A count of visible people alone misses that distinction.

We published [the design and twelve claims](https://github.com/weklund/mimetic-lab/commit/eb6fb3995796658db37f9a14c1028317a5c9af1f) before [implementation](https://github.com/weklund/mimetic-lab/commit/f1dd5c2d763231863996626c08fa4a0c4da73ee5) or new trials. [The archived run and independent audit](https://github.com/weklund/mimetic-lab/commit/a3b79b11d9c76c0ac06c44451c46c2ce6c965016) cover both openings, 1,671,168 paths and 401,080,320 updates. Eight claims reproduced under the registered rules. Two were refuted and two remain open.

![Probability of reaching unanimity by weight, visibility and selection for all rules and the linear rule](../c3e/visibility.svg)

## How to read the experiment

In [C3d](c3d.md), moving from four recent positions to all eleven others simultaneously changed how many people were visible, which people were visible, and the largest lead they could exert. C3e separates these changes.

Twelve people each take twenty turns. At every turn one person replaces their latest choice of Alex, Casey or abstention. Both targets are external. An actor sees only other people's current positions and receives a new private signal correlated with a shared latent side H. One person initially names Alex and acts last in round one. The split opening assigns five people to each side and two blanks.

A panel name gives **who enters the calculation** followed by **the total weight available**.

- **A** counts all eleven others. **S** samples four of the eleven uniformly without replacement at every visit. **R** counts the four newest positions.
- At weight w the effective lead is w times the signed sum divided by panel size, including blanks. For example, if three of four support Alex and one supports Casey, the lead is 2 at weight four, 3.5 at seven and 5.5 at eleven. Each person in S11 or R11 carries 2.75 units of weight.
- **C** uses all eleven, preserving the signed sum up to magnitude four and clipping it there. **O** ignores public votes.

At any fixed roster S and A have the same expected signed lead because a uniform four-person sample includes each other position with probability 4/11. A four-person sample also introduces sampling variance whenever the eleven positions differ. Showing all eleven removes that source of noise. The A versus S contrast therefore combines a wider view with less sampling noise, even with the same expected lead. The five response curves convert leads into pressure, then a noisy ballot updates the next roster. Holding the weight fixed therefore matches the maximum and the expected signed lead at a given roster. It leaves room for different realized pressures over time.

A hit means **all twelve current positions** name one target at the same time at least once by update 240. There is no early stop. Sustained agreement requires a hit followed by twelve further visits with the same unanimous side. Terminal agreement asks only about update 240. A miss scores 241 for time to first hit. These definitions retain paths where the group changes sides, breaks up or never agrees.

## Accounting for the C3d difference

C3d's 41.96-point increase replicated at **42.06 points** on fresh draws (A11 minus R4). The table allocates that difference by switching from newest to sampled positions at weight four, then averaging the two possible orders of changing weight and visibility. All entries are percentage points. Rounding is for display.

| Change | Primary opening | Split opening |
| --- | ---: | ---: |
| Replace newest four with random four at weight four | −2.59 | −2.62 |
| Raise total weight, averaging the effects with four sampled and eleven visible | +43.55 | +43.39 |
| Expand visibility, averaging the effects at weights four and eleven | +1.10 | +1.12 |
| Total from R4 to A11 | **+42.06** | **+41.88** |

The weight contribution exceeds the total because replacing the newest positions with a random sample lowers the starting rate. The −2.59-point contribution is specific to sampling at weight four. At weight seven the corresponding change is −11.94 points. This is an accounting identity for a specified route through the experiment. On another route, raising weight first for the newest four adds 44.69 points, switching to random sampling at eleven subtracts 4.81 and expanding visibility adds 2.19. For the split opening those changes are +44.42, −4.76 and +2.22. Both routes give the same total before rounding.

The central prediction L144 asked whether the average weight effect exceeds the **absolute** average visibility effect by at least 15 points. The observed advantage is 42.44 points. Algebraically it is the smaller of A11 minus S4 and S11 minus A4. Both lower bounds exceed 39 points. For the divided opening the advantage is 42.27 points (L151). These are averages across five specific responses. They do not say every response is sensitive to weight.

## Which rules produced these results?

The five primary columns below each use 16,384 groups. The last two columns average the five rules equally for their respective openings. Every entry gives the percentage reaching unanimity. The linear **rule R** is independent of the **panel R** indicating recency.

| Panel | Sign U | Diminishing W | Linear R | Convex V | Threshold T | Primary mean | Split mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A4 | 1.23% | 1.35% | 0.87% | 0.39% | 0.07% | 0.78% | 0.81% |
| S4 | 0.81% | 1.08% | 0.87% | 0.59% | 0.48% | 0.77% | 0.79% |
| R4 | 1.28% | 2.80% | 4.06% | 5.71% | 2.93% | 3.35% | 3.41% |
| A7 | 1.23% | 6.20% | 22.52% | 84.50% | 2.39% | 23.37% | 23.23% |
| S7 | 0.81% | 4.52% | 20.05% | 87.37% | 2.40% | 23.03% | 22.80% |
| R7 | 1.28% | 11.38% | 56.73% | 100.00% | 5.47% | 34.97% | 34.92% |
| A11 | 1.23% | 21.25% | 98.31% | 100.00% | 6.27% | 45.41% | 45.30% |
| S11 | 0.81% | 16.67% | 96.25% | 100.00% | 2.40% | 43.23% | 43.08% |
| R11 | 1.28% | 33.52% | 99.93% | 100.00% | 5.47% | 48.04% | 47.83% |
| C | 1.23% | 4.03% | 7.59% | 15.89% | 6.27% | 7.00% | 7.15% |

- **There is no weight effect under U.** Positive rescaling preserves the sign. With the same ballot draws, all U paths within each panel were byte-identical across weights. C and A4 also agreed for U. Under T the threshold of three requires a two-vote net lead in a four-person panel at both weights seven and eleven. That explains the repeated T rates for S and R.
- **Recency matters most in the middle of this grid.** At weight seven the newest four produced 9,780 additional hits across five rules compared with sampled positions. Linear reinforcement supplied 6,009 of them (61.44%). Every new vote immediately enters the recent panel and three positions carry over. A uniform panel redraws its members. L148 tests that whole difference. It does not isolate the age of a vote from overlap or the speed at which a new choice becomes visible.
- **Visibility effects can cancel.** At weight seven the mean difference A7 minus S7 was +0.33 points. Linear reinforcement gained 2.47 points while convex reinforcement lost 2.87. At weight eleven both convex arms hit in every trial. Floor and ceiling effects limit what differences can be observed.
- **The normalization matters.** A4 reduces a three-vote lead to 12/11. C keeps it at three. Even with the same maximum, the observed hit rate rose from 0.78% to 7.00%. The interval excludes zero but includes the registered minimum of five points. L152 remains open.
- In the separate O control, neither opening produced a hit in 16,384 groups. This finite sample does not imply impossibility.

## All registered decisions

Each comparison uses 16,384 independent group indices with openings, private signals and ballot uniforms paired as [registered](c3e-design.md#feasibility-and-budget). Within each index the five rules receive equal weight. The nineteen two-sided Hoeffding intervals use Bonferroni adjustment for at least 95% simultaneous coverage under the simulation design. The uncertainty is Monte Carlo error. For probability differences the units are percentage points. Only L150 uses updates. Unless indicated the outcome is a hit in the primary opening. The interaction subtracts the low-weight visibility effect from the high-weight one.

A minimum passes if the lower bound reaches it, and fails if the upper bound falls short. An equivalence claim passes only with the whole interval inside the band and fails if the entire interval lies outside on one side. Every component must pass for a claim to reproduce. One failed component refutes a compound claim. Other cases remain open (`stated` on the map). Decisions use unrounded endpoints.

| Claim | Comparison | Limit | Estimate | Interval | Component | Claim verdict |
| --- | --- | ---: | ---: | ---: | --- | --- |
| L141 | A11 − R4 | ≥30 | 42.06 | 39.213 to 44.904 | reproduced | reproduced |
| L142 | A11 − A4 | ≥20 | 44.63 | 41.785 to 47.476 | reproduced | reproduced |
| L143 | S11 − S4 | ≥20 | 42.46 | 39.615 to 45.307 | reproduced | reproduced |
| L144 | A11 − S4 | ≥15 | 44.65 | 41.802 to 47.493 | reproduced | reproduced |
|  | S11 − A4 | ≥15 | 42.44 | 39.598 to 45.289 | reproduced |  |
| L145 | A11 − S11 | ±5 | 2.19 | −0.659 to 5.032 | open | open |
|  | A4 − S4 | ±5 | 0.02 | −2.828 to 2.863 | reproduced |  |
| L146 | A7 − S7 | ≥5 | 0.33 | −2.511 to 3.180 | refuted | refuted |
| L147 | A11 − S11 − A4 + S4 | ±10 | 2.17 | −3.522 to 7.860 | reproduced | reproduced |
| L148 | R11 − S11 | ±5 | 4.81 | 1.968 to 7.659 | open | refuted |
|  | R4 − S4 | ±5 | 2.59 | −0.256 to 5.435 | open |  |
|  | R7 − S7 | ±5 | 11.94 | 9.093 to 14.784 | refuted |  |
| L149 | A11 − A4 sustained | ≥15 | 31.87 | 29.025 to 34.716 | reproduced | reproduced |
|  | S11 − S4 sustained | ≥15 | 30.56 | 27.711 to 33.402 | reproduced |  |
| L150 | A4 − A11 updates | ≥24 | 80.51 | 73.677 to 87.335 | reproduced | reproduced |
|  | S4 − S11 updates | ≥24 | 76.18 | 69.346 to 83.004 | reproduced |  |
| L151 | A11 − S4 split | ≥15 | 44.51 | 41.662 to 47.354 | reproduced | reproduced |
|  | S11 − A4 split | ≥15 | 42.27 | 39.420 to 45.111 | reproduced |  |
| L152 | C − A4 | ≥5 | 6.22 | 3.375 to 9.066 | open | open |

**L145 stays open.** We cannot claim that broader visibility changes unanimity by at most five points at both endpoint weights. The upper bound at eleven is 5.032. L146 rules out a five-point advantage at seven. L147 puts the difference between endpoint visibility effects within ten points, leaving intermediate weights and individual rules free to differ. L148 fails because the interval at seven sits wholly above five.

## Formation and persistence

These are primary counts out of 81,920 rule-by-group observations per panel, except O with 16,384. Each group index appears in all five rules, so the 81,920 observations are dependent. Alex and Casey name the first unanimous target. Aligned counts first hits matching the latent sign H, with misses contributing zero. H supplies a correlation in private inputs and conveys no information about guilt. Capped time is in updates. The last two columns average absolute effective lead and absolute pressure across all visits.

| Panel | Hits | By 12 | Terminal | Sustained | Alex | Casey | Aligned | Capped time | Lead | Pressure |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A4 | 641 | 12 | 9 | 1 | 352 | 289 | 595 | 240.13 | 1.02 | 0.82 |
| S4 | 627 | 7 | 6 | 1 | 338 | 289 | 581 | 240.15 | 1.29 | 0.92 |
| R4 | 2,748 | 34 | 32 | 2 | 1,445 | 1,303 | 2,364 | 237.18 | 1.47 | 1.05 |
| A7 | 19,142 | 37 | 4,536 | 11,688 | 10,035 | 9,107 | 16,454 | 210.26 | 2.65 | 2.17 |
| S7 | 18,868 | 42 | 3,862 | 11,633 | 9,992 | 8,876 | 15,699 | 209.95 | 2.95 | 2.36 |
| R7 | 28,648 | 1,604 | 6,749 | 16,360 | 16,011 | 12,637 | 20,829 | 180.47 | 3.59 | 3.01 |
| A11 | 37,202 | 392 | 19,020 | 26,109 | 23,089 | 14,113 | 26,672 | 159.63 | 6.25 | 7.10 |
| S11 | 35,411 | 386 | 18,630 | 25,033 | 22,237 | 13,174 | 24,839 | 163.97 | 6.08 | 6.84 |
| R11 | 39,354 | 7,004 | 19,615 | 28,294 | 27,434 | 11,920 | 25,399 | 145.86 | 6.82 | 7.45 |
| C | 5,737 | 34 | 78 | 6 | 3,110 | 2,627 | 5,225 | 233.21 | 3.25 | 2.27 |
| O | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 241.00 | 0.00 | 0.00 |

At a given total weight, all three panels agree exactly on the chance of **holding** an already unanimous side for another round, conditional on the same rule, side and H. Every visible person agrees until the first break. The next actor's effective lead therefore stays at magnitude w, and the chance of twelve more confirmations is p¹² for the corresponding one-step probability p averaged over the private signal. C shares this calculation with weight four. This is an analytic control. We evaluated the formula in both orientations for every family, weight and latent sign. The check compares conditional probabilities from the equations. Observed survival frequencies on selected paths can differ.

That equality permits different rates of reaching unanimity, different first targets, and different numbers of opportunities to hold or recover. At weight seven, R7 already recorded 1,604 hits by the end of round one compared with 42 for S7. The experiment has no collective action ending the process. [L130](../../lean/SackTheorem/AccumulatingCrowd.lean) concerns deterministic choices. The stochastic C3e model permits a break after any hit.

## Limits and next question

The title refers to the question of how a crowd’s support accumulates. In this model **w is a fixed multiplier** throughout each run. People can join, withdraw or switch sides, changing the signed count. The multiplier itself never accumulates. We make no claim that this parameter represents Girard’s account of accumulating support.

A11 uses the net count of actual supporters minus opponents. A4 still grows with that count, at 4/11 of a unit per person. C preserves the unit contribution until the net lead reaches four. L142 isolates the first rescaling with everyone visible. L152 asks whether retaining unit contributions only up to four is enough for the five-point gain. S11 instead gives four people the potential influence of eleven. It can make a small panel exert the full force of a larger crowd. There is no evidence in this experiment that humans do that. A different mapping between count and pressure could produce different results. No prior rivalry, origin of the crisis, expulsion or peace is modeled. G4 keeps its previous status.

For [#66](https://github.com/weklund/mimetic-lab/issues/66) a useful next comparison is to hold panel size and total weight fixed while independently varying how soon a new vote appears and how many of the same people remain visible on the next turn. That would help distinguish rapid transmission from persistent overlap in the R7 result.

## Reproduction

Use Python 3.12 and the [pinned packages](../e2/requirements.txt) at the repository root.

```sh
python -m unittest eval.c3e.test_c3e -v
python -m eval.c3e --replay
python -m eval.c3e.audit
python -m eval.c3e.illustrate --check
```

[Primary archive](../c3e/primary.bin.gz) · [Split archive](../c3e/split.bin.gz) · [Time curves](../c3e/trajectories.csv) · [All cell totals, exposure histograms, uncompressed hashes and decisions](../c3e/results.json)

Each gzip file starts with one 16,384 by 12 matrix of signed bytes for the opening. It then contains 51 cells in [registered order](c3e-design.md#feasibility-and-budget). Each cell has 16,384 rows of 48 bytes. Each byte packs five ballots in chronological order, least significant base-three digit first. Digits 0, 1 and 2 mean abstain, Alex and Casey. Combining an opening and ballots reconstructs every visit. The raw exposure histogram counts absolute signed sums before scaling or clipping, with O set to zero. The time curves count groups currently unanimous and those ever unanimous at each update.

Replay regenerates every draw and compares the uncompressed archives, reports and curves. The [independent audit](../c3e/audit.py) imports neither the model nor the scorer. It reconstructs rosters by actor ID, checks exposure counts and outcomes on all paths, and independently scores every comparison. Its scalar queue checks four complete paths per cell, 97,920 choices. Tests also cover all 330 four-person samples on fixed rosters, the paired sign control, conditional survival, duration boundaries, both decomposition routes, corrupted archives and missing decision components.

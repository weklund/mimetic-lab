# C3k · The Fragility of Consensus

[Milestone 29](https://github.com/weklund/mimetic-lab/milestone/29) · [Published preregistration](https://github.com/weklund/mimetic-lab/commit/ed1bf9b0d191c28289224d9d8dc402371a3da939) · [Design](c3k-design.md) · [Claim map](../../claims/claims.yaml) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66)

**Unanimity broke quickly. When it returned, the crowd usually named the original target.** Under opposing private evidence and convex response, the first unanimous spell lasted a median of seven ticks. Within 60 ticks of a break, 68.40–71.00% of worlds reached unanimity again. Among those returns, 92.62–92.76% named the original target.

These ranges span the primary and split openings on routes 1100 and 0011. Both connect the same twelve voters in two groups of six. At every tick one voter in each group updates simultaneously. Each reads four votes aged 1, 2, 4 and 5 ticks. Route 1100 brings the two newest votes across groups. Route 0011 brings the two oldest. The groups have opposite underlying directions, and each private sign independently follows its own group direction with probability two thirds. A vote can name Alex, name Casey or be blank.

![Left, survival of the first unanimous spell. Right, cumulative first returns to the original or opposite target after a break. The clocks begin at different events.](../c3k/spells.svg)

The figure follows the primary opening with route 1100. Of 32,768 worlds, **23,289** reached unanimity by tick 120. Of these, **23,267** broke within 60 more ticks. Among the breaks, 15,323 returned to the original target (65.86%), 1,196 to the alternative (5.14%) and 6,748 had no observed return (29.00%). Conditioning on the 16,519 returns instead gives 92.76% for the original target.

## Four questions

### 1. How long does agreement last?

[C3j](c3j.md) counted agreement at any time and again at tick 120. Here even a first hit at tick 120 gets a full 60 further ticks. We count the entry tick as the first tick of the spell. Only 22 to 34 spells per main convex cell remained unbroken throughout follow-up. Mean duration capped at 60 ranged from **9.38 to 9.42 ticks**. The corresponding median was seven in all four cells, two under linear response and one under each other rule.

L299 asked whether at least half of convex entrants would stay unanimous for six further ticks. All four estimates exceeded 50%, but three lower limits fell below it. L299 stays unresolved. The other four survival predictions were refuted.

### 2. Who breaks it?

A solo departure means one voter leaves and the other retains the target. In the convex cells, **95.74–95.87% of all breaks were solo abstentions**. Only 1.37–1.45% were solo reversals to the other target. Joint departures accounted for 2.73–2.84%. We assign no first mover within a simultaneous joint break.

The group whose underlying evidence opposed the target supplied 55.16–55.68% of solo departures. All four lower limits exceed an equal split, yet none reaches the registered 55% mark. For solo reversals the observed shares were 57.45–60.50%, based on only 314–340 events per cell. **Both predictions remain unresolved** (L304 and L309). A blank records withdrawal of a vote and tells us nothing about motive.

### 3. Does unanimity return?

Only convex response cleared the 50% return minimum (L314). In the four main convex cells the descriptive return rates after solo abstentions were 68.96–71.56%, compared with 48.76–52.35% after solo reversals and 57.76–61.36% after joint breaks. These subgroups emerged during the simulation. The comparison does not isolate a causal effect of the type of break.

A voter keeps a changed vote for six ticks. The original target can first return at lag six. A different target can win at lag five if both voters switch at the break and the other five pairs all follow. A development test caught an overly strict six-tick check. We corrected it and tested both earliest returns before running the full sample. The design's next-tick exclusion and all scoring rules were unchanged.

### 4. Does the crowd select the same target?

Linear and convex response cleared the 55% minimum among observed returns (L318 and L319). Linear response returned rarely, with only 205–225 observed returns per cell. Of these 72.20–78.97% selected the same target. Convex response returned often and retained its first target in over 92% of returns. In two sign-response cells there were no observed returns, so their same-target probabilities have no sample estimate.

## What follows from the voting rules?

While all twelve agree, every displayed vote is identical. Each panel has the same total pressure regardless of routing. If the two voters independently retain the target with probabilities p and q, the chance of lasting d more ticks is **(pq)ᵈ**. The per-tick chances of a solo departure by A and B are (1−p)q and p(1−q). Under opposing evidence, swapping groups and reversing signs lets us always take A to be the group favoring the first target. The exact first-spell law then depends only on the response rule. Neither the route nor the way the crowd arrived at unanimity enters it.

After a break, panel composition matters again. The [finite-state calculation](../c3k/benchmark.py) represents each of six consecutive pairs by its nine possible votes, giving 531,441 rosters. It starts from the eight possible breaking pairs conditional on a break. Each step drops the oldest pair, integrates over both private signals and ballot choices, and removes probability mass at the first return to either target. We verified conservation of probability through 60 steps. This is a numerical calculation of the model in floating point.

For convex response the calculation gives a 50.87% chance of surviving six more ticks. The conflicting group supplies 55.66% of solo departures and 60.10% of solo reversals. The three corresponding simulation tests stay unresolved under the registered rule. The numerical calculation predicts a return rate of 61.58% for local voting, 70.61% for 1100 and 68.50% for 0011. The same-target shares among these returns are 95.75%, 92.67% and 92.50%, respectively. A route can increase the chance of returning while reducing the share of returns to the original target.

All **100 numerical benchmarks fell within the registered intervals**, including two uninformative [0,1] intervals. These checks use the same assigned voting law as the simulation. They provide no independent evidence about people.

## Registered results

**3 reproduced, 8 refuted and 14 unresolved.** The [100 intervals](../c3k/intervals.csv) use equal-tailed Clopper–Pearson limits with a Bonferroni correction. They cover Monte Carlo uncertainty. Each test must clear the mark in all four cells. World counts are conditional on the eligible event. Reused routes do not multiply the sample size.

The primary opening starts with one Alex vote. Split randomly distributes five votes per side and two blanks. The [cell summaries](../c3k/cells.csv) also include shared and independent directions, local voting and an opposed start with six votes per side. These are descriptive controls. The two environment extremes and their independent mixture use identical draws within a world. This identity applies to whole trajectories. Conditional percentages can have different denominators across environments.

All 334 previous records are unchanged. These model results do not resolve G4. No expulsion, subsequent peace or human behavior was observed.

<!-- C3k tables -->

### Convex response under opposing evidence

Each entry gives successes / eligible worlds, then the percentage and simultaneous 95% limits. The same 32,768 worlds per opening are reused across routes.

| Test | Primary 1100 | Primary 0011 | Split 1100 | Split 0011 |
| --- | ---: | ---: | ---: | ---: |
| L299 Survival | 11,978/23,289<br>51.43 [50.29, 52.57] | 11,725/22,986<br>51.01 [49.86, 52.16] | 11,893/23,428<br>50.76 [49.62, 51.90] | 11,687/22,899<br>51.04 [49.88, 52.19] |
| L304 Departure | 12,481/22,607<br>55.21 [54.05, 56.36] | 12,404/22,334<br>55.54 [54.38, 56.70] | 12,660/22,738<br>55.68 [54.53, 56.82] | 12,259/22,226<br>55.16 [53.99, 56.32] |
| L309 Reversal | 193/319<br>60.50 [50.64, 69.81] | 185/322<br>57.45 [47.61, 66.90] | 201/340<br>59.12 [49.55, 68.23] | 182/314<br>57.96 [47.99, 67.50] |
| L314 Return | 16,519/23,267<br>71.00 [69.95, 72.03] | 15,798/22,961<br>68.80 [67.73, 69.86] | 16,590/23,394<br>70.92 [69.87, 71.94] | 15,644/22,870<br>68.40 [67.33, 69.47] |
| L319 Same | 15,323/16,519<br>92.76 [92.03, 93.44] | 14,641/15,798<br>92.68 [91.93, 93.38] | 15,373/16,590<br>92.66 [91.93, 93.35] | 14,489/15,644<br>92.62 [91.86, 93.32] |

### Claim decisions

Each row requires both routes in both openings. Stated means unresolved.

| Test | U | W | R | V | T |
| --- | --- | --- | --- | --- | --- |
| Survival ≥ 50% | L296 refuted | L297 refuted | L298 refuted | L299 stated | L300 refuted |
| Departure ≥ 55% | L301 stated | L302 stated | L303 stated | L304 stated | L305 stated |
| Reversal ≥ 55% | L306 stated | L307 stated | L308 stated | L309 stated | L310 stated |
| Return ≥ 50% | L311 refuted | L312 refuted | L313 refuted | L314 reproduced | L315 refuted |
| Same ≥ 55% | L316 stated | L317 stated | L318 reproduced | L319 reproduced | L320 stated |

### Probabilities calculated from the voting rules

Percentages under opposing directions. The first three probabilities are route invariant. Return and Same show 1100 / 0011. The latter conditions on a return within 60 ticks.

| Response | Survival | Departure | Reversal | Return | Same |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sign (U) | 0.01 | 56.81 | 60.86 | 0.18 / 0.17 | 60.83 / 61.03 |
| Diminishing (W) | 0.13 | 56.45 | 60.70 | 1.07 / 1.02 | 68.12 / 68.40 |
| Linear (R) | 2.04 | 56.10 | 60.48 | 6.61 / 6.38 | 77.18 / 77.46 |
| Convex (V) | 50.87 | 55.66 | 60.10 | 70.61 / 68.50 | 92.67 / 92.50 |
| Threshold (T) | 0.04 | 56.58 | 60.77 | 0.56 / 0.54 | 66.58 / 66.91 |

<!-- End C3k tables -->

## Exploratory checks after review

These [recounts](../c3k/followups.py) use only the existing first returns and numerical benchmarks. The time bands were chosen after looking at the data. [Results for every rule](../c3k/followups.json) leave all registered verdicts intact.

### Target identity depends on when we observe the first return

Under convex response and opposing evidence, the share naming the original target among **first returns in each band** varied across the four main cells as follows.

| Ticks after the first break | Original target among returns in that band |
| --- | ---: |
| 1–12 | 99.97–99.99% |
| 13–30 | 95.37–95.82% |
| 31–60 | 65.74–67.63% |
| 49–60, a subset of the previous row | 55.74–58.12% |

Among observed first returns, the median wait was 10–11 ticks for the original target and 44–45 for the alternative. Early returns dominate the overall 93% share. The later bands contain worlds that had yet to agree again. These conditional differences cannot establish that waiting caused the change.

### Outcomes per break

The finite-state calculation for convex response under opposing directions gives these percentages over **all first breaks**, including breaks with no observed return.

| Route | Original target by 60 | Alternative by 60 | No return by 60 |
| --- | ---: | ---: | ---: |
| Local 0000 | 58.96% | 2.62% | 38.42% |
| Connected 1100 | 65.44% | 5.18% | 29.39% |
| Connected 0011 | 63.36% | 5.14% | 31.50% |

Each connected route raises the probability of returning to the first target and nearly doubles the probability of reaching the alternative. Conditioning on a return hides part of that change. Columns are rounded independently.

### Numerical predictions and simulation verdicts

For each claim, compare its minimum with the smaller of the two connected-route numerical probabilities. These probabilities apply to either opening under opposing evidence because the unanimous roster fixes the starting state up to symmetry.

| Registered decision | Claims | Numerical values reaching the minimum on both routes |
| --- | ---: | ---: |
| Reproduced | 3 | 3 |
| Refuted | 8 | 0 |
| Unresolved | 14 | 14 |

For example, the calculated conflicting share of solo departures under convex response clears the 55% mark by just 0.66 percentage points. For L316, sign response produced zero eligible returns in primary 1100 and split 0011 and just one in each of the other two cells. The deterministic calculation helps explain uncertainty in the sampled decisions. It cannot replace the four required simultaneous lower limits or establish a formal proof.

## Reproduction and archives

[Implementation before full trials](https://github.com/weklund/mimetic-lab/commit/085b04938ab85a224b5418168ba82fd7f7c0dfc6) · [Archived evidence](https://github.com/weklund/mimetic-lab/commit/272a5f62a2240d3398015fb7f297b6a38df36a27) · [Independent reconstruction](../c3k/audit.py)

Use Python 3.12 and the [pinned packages](../e2/requirements.txt) from the repository root.

```sh
python -m unittest eval.c3k.test_c3k -v
for rule in U W R V T
do
  python -m eval.c3k --replay --rule "$rule"
  python -m eval.c3k.audit --rule "$rule"
  python -m eval.c3k.benchmark --rule "$rule" --check
done
python -m eval.c3k.report --check
python -m eval.c3k.followups --check
```

The audit reconstructed **2,123,366,400 ballots in 4,423,680 histories** from the tick schedule, directed voter graph and scalar probability cutoffs. It compared each ballot hash, world event, timing curve, binomial tail and decision. No registered endpoint, sample size or threshold changed.

The [archives](../c3k/) include per-rule JSON counts, benchmark probabilities, tick CSVs and gzip event records. The three blocks are primary, split and opposed. Each starts with 32,768 rows of twelve signed opening bytes, then two signed vectors of 32,768 independent directions A and B. The routes follow in order 0000, 1100, 0011, each with shared, independent and opposing evidence. Each cell has 32,768 rows of seven signed bytes.

The fields are entry tick H, first target C, break offset D, the A and B ballots at the break, return offset and return target. Alex is +1 and Casey is −1. Zero times mean inapplicable, 61 means censored and a zero ballot at an observed break means a blank. Each SHA-256 covers the row-major 32,768 by 480 signed ballots, A then B per tick.

In the tick CSVs, survival counts use elapsed time since H, and cumulative return counts use time since the break. In the cell CSV, solo and reversal direction counts cover only worlds with opposite directions. Break subtype counts cover all observed breaks. A missing median means zero entrants or survival above one half at the limit. In the per-rule JSON, break-pair matrices use A for rows, B for columns, each in retain, abstain, reverse order. Each benchmark curve gives survival, cumulative first return to C and cumulative first return to its alternative at offsets 0 through 60.

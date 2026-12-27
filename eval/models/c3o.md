# C3o · The Memory of the Crowd

Here **memory** means that earlier public votes can affect later votes in a simulation. The agents store no private history. The study makes no claim about human cognition or the truth of Girard’s theory.

[Milestone 33](https://github.com/weklund/mimetic-lab/milestone/33) · [Preregistration](https://github.com/weklund/mimetic-lab/blob/b7662606dbe826e453bb2029f811a9f307aa6dd3/eval/models/c3o-design.md) · [Implementation before trials](https://github.com/weklund/mimetic-lab/commit/9d7165a6fe86c837b7d85a747d1dd4f7e03dc148) · [Evidence archive](https://github.com/weklund/mimetic-lab/commit/157934826c6cfda7b803a6cdc707f78eb4390471) · [Claims L482–L557](../../claims/claims.yaml)

Two simulated groups can show voters the same posts, have the same vote totals in each group and cast the same next ballots, yet diverge **one vote later**. One pair of votes is hidden now but will become visible. Another will leave before anyone sees it again. Swapping those pairs changed the next vote that could see the difference under all five rules. Only the convex rule carried a shift of at least one percentage point in average target balance over ticks 109–120.

How much history matters depends on what we want to predict. Matching **five** recent pairs guarantees the same entire future under shared inputs. Under convex response, matching **two** brought the average late difference within one point for both routes, both voters and both directions of copying. Whether **one** suffices remains open.

![Two pairs trade places without changing the next visible posts. Under convex response, matching two pairs suffices for late balance within one point. Whether one suffices is open.](../c3o/memory.svg)

## What can carry an earlier intervention forward?

[C3n](c3n.md#exploratory-analyses-of-recurrence) found that repeated reversals could shift *which* target won unanimous support long after the assignments ended. Comparing just the worlds that reached early agreement selects different populations under the two schedules. Here we intervene after tick 47 in **every** world. We can then trace how a difference in the public roster changes subsequent ballots, including in worlds that never agreed early.

Each tick, two voters replace the oldest pair in a roster of twelve. Each sees one vote of each age 1, 2, 4 and 5. A 1 in the route selects the other group at that age. The two connected routes, 1100 and 0011, put cross-group exposure first or last. We test each assigned voter, A and B, separately. The local route 0000 contributes diagnostics and counts toward the uncertainty correction. We use the same five responses as in [the design](c3o-design.md#process-and-clock) — sign U, diminishing W, linear R, convex V and threshold T.

### 1. Which matches guarantee the same future?

[L482 in Lean](../../lean/SackTheorem/CrowdMemory.lean) uses one shared time-indexed function of the four visible pairs. That function incorporates the route and future inputs. Equal visible pairs force the same new pair. The next roster also retains ages 1 through 5 and discards age 6. Matching those five therefore gives equal rosters after one update. Induction gives equality after every subsequent update.

A counterexample copies the pair of age 4. Move one pair of alternative votes between ages 3 and 6. Both totals and the visible panel agree. The first new pair agrees too. The second differs because only the former age 3 enters view. This establishes that the four visible pairs alone can be insufficient in this class. It leaves open which information each particular response rule needs. The proof covers the state transition assumption. The [four axiom checks](../../lean/SackTheorem/CrowdMemoryAxiomAudit.lean) and the tests of the Python simulation are separate.

### 2. How many pairs suffice for a small average difference?

History P assigns four reversals to one voter. History L assigns only the last, at tick 30. Both use common draws. After tick 47 we copy the newest *k* pairs from L into P to make Pk, and from P into L to make Lk. We measure **Pk minus L** and **P minus Lk**. In each comparison the newest pairs match and the older pairs vary in the same direction.

Target balance is half the difference between time unanimous for the alternative and time unanimous for the original. Moving one percentage point from original to alternative raises balance by one point. Time divided, including any blank, can also change. We therefore report both target rates and division. We measure early balance E at ticks 53–64, after every position has voted again, and late balance L and division D at 109–120.

Under V the unedited schedules differed by **4.307–4.699 points early** and **1.445–1.629 late** toward the alternative. Late division differed by −0.038 to +0.049 points. The other four rules failed the initial shift requirement, so small differences after matching tell us little about how they lose an effect.

- **One pair.** For 0011, voter B, P1 minus L was +0.914 points with bounds [+0.829, +0.998]. This one comparison refutes the prediction that *every* difference reaches one point (L501). The other seven intervals cross one, leaving equivalence (L521) unresolved. For example, 1100, voter A, P minus L1 was +1.060 [+0.971, +1.148].
- **Two to four pairs.** At two, the largest upper bound was +0.775. All intervals from there onward lay within ±1. Even at four, every connected interval under V was above zero. A small average effect can coexist with real differences in the subsequent votes.
- **Five pairs.** P5 followed L and L5 followed P exactly from tick 48 in every replay. The general sampling formula in the table still assigns a small radius to zero-variance observations. The proof and path comparisons establish exact equality.

Two is the first depth that passes the registered sufficiency test. L521 prevents a claim of minimality. The hybrid rosters depend on how the histories share random draws, and some may be unusual under the unedited process.

### 3. Can hidden positions change the vote?

In L, place two alternative votes at age 3 and two original votes at age 6 (HA). Exchange these pairs for HO. Group totals and the visible posts at tick 48 agree. Every new ballot at 48 matched. At tick 49 the younger pair enters view at age 4 and the older has left. The share of new votes for the alternative (B) increased by **14.289–20.740 points** across the connected comparisons. Each rule cleared the one-point requirement at 49.

### 4. How long does that difference last?

Only V met both the early and persistent requirements. Its target balance shifted **4.871–5.108 points early** and **1.546–1.694 late**. Late division rose **0.208–0.301 points**. All four intervals for that increase exclude zero and stay inside the one-point tolerance. The hidden swap deliberately imposes two unanimous pairs. Its effect size describes that intervention alone.

The model can pass information forward by letting today's public votes influence tomorrow's votes. No individual stores a private record of past assignments. These results concern the specified clock, routes, coupling and response rules. They leave the empirical questions about people, victim selection and Girard open, including G4 and [priority 2](https://github.com/weklund/mimetic-lab/issues/66).

## Evidence and decisions

[420 branch summaries](../c3o/cells.csv) · [1,110 paired intervals](../c3o/intervals.csv) · [75 decisions](../c3o/verdicts.csv)

Each comparison uses 262,144 independent paired worlds. The 420 branches reuse draws across comparisons. We use simultaneous 95% empirical Bernstein bounds with the [registered correction](c3o-design.md#fresh-sample-and-simultaneous-bounds). Every required interval must lie in the predicted region. A single disjoint interval refutes the prediction. The rest remain stated. Decisions use unrounded limits. Only connected routes score. Numerical values in the CSV files are fractions. The tables below use percentage points.

<!-- C3o results -->

### Registered simulation decisions

Of 75 predictions, **38 reproduced, 36 were refuted and 1 remains stated**. Stated means unresolved. The theorem is separate. IDs run from left to right in rule order.

| IDs | Comparison | Field | Region | U | W | R | V | T |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L483–487 | Natural | E | ≥1 | refuted | refuted | refuted | reproduced | refuted |
| L488–492 | Natural | L | ≥1 | refuted | refuted | refuted | reproduced | refuted |
| L493–497 | Natural | D | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L498–502 | Match 1 | L | ≥1 | refuted | refuted | refuted | refuted | refuted |
| L503–507 | Match 2 | L | ≥1 | refuted | refuted | refuted | refuted | refuted |
| L508–512 | Match 3 | L | ≥1 | refuted | refuted | refuted | refuted | refuted |
| L513–517 | Match 4 | L | ≥1 | refuted | refuted | refuted | refuted | refuted |
| L518–522 | Match 1 | L | within ±1 | reproduced | reproduced | reproduced | stated | reproduced |
| L523–527 | Match 2 | L | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L528–532 | Match 3 | L | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L533–537 | Match 4 | L | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L538–542 | Hidden | B | ≥1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L543–547 | Hidden | E | ≥1 | refuted | refuted | refuted | reproduced | refuted |
| L548–552 | Hidden | L | ≥1 | refuted | refuted | refuted | reproduced | refuted |
| L553–557 | Hidden | D | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |

### Joint requirements

| Rule | Natural shift | Matching depth | Early hidden effect | Persistent hidden effect |
| --- | --- | --- | --- | --- |
| U | refuted | No established natural shift | refuted | refuted |
| W | refuted | No established natural shift | refuted | refuted |
| R | refuted | No established natural shift | refuted | refuted |
| V | reproduced | 2 (sufficient) | reproduced | reproduced |
| T | refuted | No established natural shift | refuted | refuted |

### Late target balance by matching depth

Ranges of point estimates in percentage points over the connected comparisons. Depth zero uses four comparisons. Each positive depth includes eight, covering both directions. Five is an exact control.

| Newest pairs matched | U | W | R | V | T |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | −0.000032 to +0.000175 | +1.445 to +1.629 | 0 |
| 1 | 0 | −0.000016 to +0.000016 | −0.000111 to +0.000159 | +0.914 to +1.060 | 0 |
| 2 | 0 | 0 to +0.000016 | 0 to +0.000111 | +0.594 to +0.700 | 0 |
| 3 | 0 | 0 to +0.000016 | 0 to +0.000111 | +0.394 to +0.457 | 0 |
| 4 | 0 | 0 to +0.000016 | 0 to +0.000032 | +0.136 to +0.163 | 0 |
| 5 | 0 | 0 | 0 | 0 | 0 |

### Swapping the hidden pairs

HA minus HO, in percentage points. Each range covers four comparisons.

| Rule | B at 49 | E at 53–64 | L at 109–120 | D at 109–120 |
| --- | ---: | ---: | ---: | ---: |
| U | +14.289 to +15.826 | +0.001 to +0.001 | 0 | 0 |
| W | +16.784 to +17.825 | +0.008 to +0.009 | −0.000016 to +0.000064 | −0.000095 to 0 |
| R | +19.194 to +19.646 | +0.080 to +0.087 | +0.001 to +0.001 | −0.001 to −0.000445 |
| V | +20.275 to +20.740 | +4.871 to +5.108 | +1.546 to +1.694 | +0.208 to +0.301 |
| T | +14.896 to +14.914 | +0.004 to +0.004 | 0 | 0 |

### Convex response in detail

Percentage points with simultaneous 95% bounds. P1 − L holds the newest pair at its L value. P − L1 holds it at its P value. The same convention applies to every depth.

| Comparison | Field | 1100 voter A | 1100 voter B | 0011 voter A | 0011 voter B |
| --- | --- | ---: | ---: | ---: | ---: |
| P − L | E | +4.699 [+4.550, +4.848] | +4.553 [+4.405, +4.701] | +4.426 [+4.282, +4.570] | +4.307 [+4.164, +4.450] |
| P − L | L | +1.629 [+1.524, +1.735] | +1.571 [+1.467, +1.675] | +1.505 [+1.404, +1.606] | +1.445 [+1.345, +1.545] |
| P − L | D | −0.038 [−0.174, +0.098] | +0.049 [−0.085, +0.183] | −0.015 [−0.148, +0.118] | −0.017 [−0.150, +0.115] |
| P1 − L | L | +1.043 [+0.954, +1.132] | +1.011 [+0.923, +1.100] | +0.957 [+0.871, +1.042] | +0.914 [+0.829, +0.998] |
| P − L1 | L | +1.060 [+0.971, +1.148] | +1.016 [+0.928, +1.104] | +0.989 [+0.903, +1.075] | +0.938 [+0.853, +1.022] |
| P2 − L | L | +0.680 [+0.604, +0.757] | +0.674 [+0.598, +0.751] | +0.620 [+0.547, +0.693] | +0.594 [+0.521, +0.666] |
| P − L2 | L | +0.700 [+0.625, +0.775] | +0.687 [+0.612, +0.763] | +0.667 [+0.593, +0.741] | +0.616 [+0.544, +0.688] |
| P3 − L | L | +0.452 [+0.385, +0.518] | +0.449 [+0.382, +0.515] | +0.397 [+0.334, +0.460] | +0.394 [+0.331, +0.457] |
| P − L3 | L | +0.457 [+0.392, +0.522] | +0.445 [+0.381, +0.510] | +0.431 [+0.367, +0.494] | +0.416 [+0.353, +0.479] |
| P4 − L | L | +0.162 [+0.113, +0.212] | +0.163 [+0.115, +0.211] | +0.136 [+0.091, +0.182] | +0.140 [+0.093, +0.187] |
| P − L4 | L | +0.162 [+0.115, +0.209] | +0.160 [+0.113, +0.207] | +0.161 [+0.114, +0.208] | +0.143 [+0.098, +0.188] |
| P5 − L | L | 0 [−0.020, +0.020] | 0 [−0.020, +0.020] | 0 [−0.020, +0.020] | 0 [−0.020, +0.020] |
| P − L5 | L | 0 [−0.020, +0.020] | 0 [−0.020, +0.020] | 0 [−0.020, +0.020] | 0 [−0.020, +0.020] |
| HA − HO | B | +20.385 [+20.074, +20.695] | +20.275 [+19.966, +20.585] | +20.633 [+20.324, +20.941] | +20.740 [+20.430, +21.049] |
| HA − HO | E | +5.108 [+4.978, +5.237] | +5.066 [+4.938, +5.195] | +4.871 [+4.744, +4.998] | +4.897 [+4.770, +5.025] |
| HA − HO | L | +1.679 [+1.574, +1.785] | +1.694 [+1.589, +1.800] | +1.546 [+1.445, +1.646] | +1.582 [+1.481, +1.684] |
| HA − HO | D | +0.289 [+0.147, +0.431] | +0.301 [+0.157, +0.444] | +0.208 [+0.068, +0.348] | +0.212 [+0.071, +0.353] |

<!-- End C3o results -->

## Exploratory analyses of public history

We chose these analyses after seeing the registered results. They reuse the same draws and leave all 75 decisions unchanged. The simultaneous bounds above apply to the original contrasts. The ranges below describe **point estimates** under convex response on the two connected routes. Each includes both voters, and each positive matching depth includes both directions of copying. We keep every route, rule, voter and direction separate in the files.

[Per-tick profiles](../c3o/profiles.csv) · [Window and convergence summaries](../c3o/windows.csv) · [Changes by age](../c3o/ages.csv) · [Replay](../c3o/convergence.py) · [Calculations](../c3o/followups.py)

![For route 1100 and voter A, both the target balance gap and the fraction of distinct rosters decline. With two pairs matched, 10,454 of 262,144 worlds still differ at tick 120.](../c3o/replay.svg)

**How fast did the gap shrink?** Across the four unedited comparisons, the average late gap was **33.5–34.7%** of its early value. It also shrank across all three windows at depths one through four and after the hidden swap. Individual ticks can move in either direction. These measurements give no decay law beyond tick 120.

**How many still differed?** After two pairs were matched, the late average met the one-point criterion, yet **3.814–4.038%** of all paired rosters still differed at tick 120. In the unedited comparison, that share was **8.310–8.662%** under V and at most **0.051%** under each other rule. Different votes can produce the same target balance. The time to an exact match depends on using the same random draws for both histories.

**Which pair mattered most when matching newest first?** Matching it first removed **34.3–36.8%** of the unedited late gap. The drops did not decline steadily with age. Adding age 4 reduced the gap by **0.034–0.073 points more** than adding age 3 across all eight comparisons. The ranking also held within each comparison after dividing by the share of worlds in which the pair differed.

Age 4 is visible at ticks 48 and 49. Age 3 is visible at 49 and 50. Each has two remaining appearances. Earlier exposure could matter, but we always matched newest first. By the time we match age 4, age 3 is already fixed. The order, the contents of the two pairs and their interactions with the rest of the roster can all affect these increments. The conditional columns also select different subsets. A test of timing would need to vary position while controlling those differences.

<!-- C3o followups -->

### 1. How quickly did the target difference shrink?

Mean target balance difference in percentage points. The middle window has the same length and sits halfway between the registered windows.

| Comparison | 53–64 | 81–92 | 109–120 |
| --- | ---: | ---: | ---: |
| Unedited | 4.307 to 4.699 | 2.584 to 2.835 | 1.445 to 1.629 |
| Match 1 | 2.561 to 2.855 | 1.641 to 1.828 | 0.914 to 1.060 |
| Match 2 | 1.952 to 2.223 | 1.081 to 1.222 | 0.594 to 0.700 |
| Match 3 | 1.464 to 1.693 | 0.711 to 0.811 | 0.394 to 0.457 |
| Match 4 | 0.641 to 0.747 | 0.262 to 0.291 | 0.136 to 0.163 |
| Match 5 | 0.000 | 0.000 | 0.000 |
| Hidden swap | 4.871 to 5.108 | 2.795 to 2.948 | 1.546 to 1.694 |

### 2. When did the complete rosters first match?

We compare all twelve named votes, including blanks. Once they match, shared future inputs keep them equal. The first two columns use **all** worlds. The last two use only worlds with different rosters immediately after the edits at tick 47. The median is the first tick when at least half of that subset had matched. Worlds still different at 120 stay in the denominator.

| Comparison | Different at 47 (%) | Different at 120 (%) | Median tick among initially different | Still different at 120 among initially different (%) |
| --- | ---: | ---: | ---: | ---: |
| Unedited | 44.703 to 47.249 | 8.310 to 8.662 | 73 to 74 | 18.320 to 18.732 |
| Match 1 | 44.703 to 47.249 | 5.589 to 5.879 | 64 to 65 | 12.356 to 12.706 |
| Match 2 | 44.242 to 46.783 | 3.814 to 4.038 | 58 to 59 | 8.424 to 8.845 |
| Match 3 | 42.865 to 45.410 | 2.472 to 2.688 | 54 | 5.701 to 6.111 |
| Match 4 | 40.506 to 42.965 | 0.878 to 1.057 | 49 | 2.118 to 2.543 |
| Match 5 | 33.972 to 36.286 | 0.000 | 48 | 0.000 |
| Hidden swap | 100.000 | 9.373 to 9.549 | 61 to 62 | 9.373 to 9.549 |

### 3. Which additional pair reduced the gap most?

For each age we subtract the balance gap after matching that pair from the gap just before matching it. A positive value means the gap shrank. The five changes sum to the unedited gap within each comparison. The last column divides the late change by the fraction of worlds whose pair actually differed. Unchanged pairs contribute exactly zero.

| Age added | Pair differed (%) | Early drop (points) | Middle drop (points) | Late drop (points) | Late drop when pair differed (points) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 29.412 to 31.494 | 1.686 to 1.914 | 0.907 to 1.026 | 0.507 to 0.586 | 1.637 to 1.931 |
| 2 | 30.185 to 32.239 | 0.604 to 0.637 | 0.556 to 0.609 | 0.320 to 0.363 | 0.999 to 1.171 |
| 3 | 30.897 to 32.840 | 0.487 to 0.530 | 0.368 to 0.418 | 0.199 to 0.243 | 0.628 to 0.783 |
| 4 | 31.648 to 33.867 | 0.823 to 0.947 | 0.449 to 0.520 | 0.254 to 0.295 | 0.770 to 0.904 |
| 5 | 32.775 to 35.147 | 0.641 to 0.747 | 0.262 to 0.291 | 0.136 to 0.163 | 0.387 to 0.497 |

<!-- End C3o followups -->

## Verification and reproduction

The [independent reconstruction](../c3o/audit.py) recovered the clocks, ballots, edited histories, paired counts and all 75 decisions. The [finite-state calculation](../c3o/benchmark.py) averaged over future draws from each sampled distribution of rosters at tick 47. All 1,110 predicted differences fell inside the corresponding intervals. The largest absolute discrepancy was 0.154 points. These calculations share the sampled histories.

For P, L, HA, HO and the two exact matches, a second calculation also averaged over histories and intervention dates from the beginning. All 390 resulting comparisons fell within bounds. The unedited late rates matched the [C3n calculation](../c3n/) within 10⁻¹¹. Matching one to four pairs depends on the joint distribution of the coupled histories. Multiplying separate distributions would lose that dependence. Neither numerical check changes a verdict.

The exploratory replay loads the archived cut states, recreates the future votes and checks all 420 branch hashes. The last differing pair cast at tick *t* leaves the roster at *t* + 6. The replay checks that no path separates after five consecutive matching pairs. It records a match at 47 if all six starting pairs agree. It treats rosters still different at 120 as right-censored. Each rule’s `*-meetings.csv` gives counts by first match tick and a final count still distinct. The [profiles](../c3o/profiles.csv) give one row per comparison per tick from 48 to 120. In [ages.csv](../c3o/ages.csv), `held_at` names the history supplying the matched pairs. Rates in all three exploratory tables on disk are fractions. An empty conditional field indicates no eligible worlds or a median beyond observation.

Use Python 3.12 with the [pinned dependencies](../e2/requirements.txt) and the repository's Lean toolchain. From the root run the following commands.

```sh
set -e
python -m unittest eval.c3o.test_c3o eval.c3o.test_followups -v
for rule in U W R V T
do
  python -m eval.c3o --replay --rule "$rule"
  python -m eval.c3o.audit --rule "$rule"
  python -m eval.c3o.convergence --rule "$rule" --check
  python -m eval.c3o.benchmark --rule "$rule" --check
done
python -m eval.c3o.report --check
python -m eval.c3o.followups --check
(cd lean && lake build)
```

For each rule, [the archive](../c3o/) contains a JSON record of totals, ballot hashes and intervals, a CSV of per-tick counts, a numerical benchmark and a gzip file. With N = 262,144, the decompressed arrays in row-major order are as follows.

| Array | Shape | Contents |
| --- | --- | --- |
| Dates | N × 4 | Unsigned bytes, A then B, earlier then later window |
| Rosters | 6 × 2 × N × 12 | Signed bytes, P then L, ticks 42–47, A then B |
| Outcomes | 6 × 14 × N × 5 | Unsigned counts EA, EO, LA, LO, B with denominators 12, 12, 12, 12, 2 |

The six conditions run in route order 0000, 1100, 0011 with A then B within each. Branches run P, L, then Pk and Lk for each increasing k, then HA and HO. SHA-256 covers signed ballot bytes in world order, with A before B at each tick. Prefix hashes span ticks 0–47. Branch hashes span the six starting pairs after edits and ticks 48–120.

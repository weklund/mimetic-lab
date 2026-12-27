# C3j · Competing Realities

[Milestone 28](https://github.com/weklund/mimetic-lab/milestone/28) · [Preregistration](https://github.com/weklund/mimetic-lab/commit/23525560266324781768b9fb28a9646b4eb1c741) · [Design and decision rules](c3j-design.md) · [Claim map](../../claims/claims.yaml) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66)

**The twelve simulated voters could agree even when their groups received conflicting evidence.** With convex response and the primary opening, 70.35% of worlds reached unanimity on the two cross-group routes we averaged, compared with 50.37% under local voting. The split opening gave 70.44% and 50.63%. Only the convex rule cleared the five-point minimum for this comparison.

![In both openings, moving from shared to opposing directions lowers agreement under both local and cross-group voting. Local voting falls further.](../c3j/evidence.svg)

## What the voters saw

[C3i](c3i.md) gave everyone a common underlying direction. Here each group has its own direction favoring Alex or Casey. Each new private signal agrees with its group direction with probability two thirds. In the opposing environment the groups favor different targets throughout the run. Individual voters can still receive the same signal. Neither target has an objectively correct label.

A tick updates one voter in each group of six. Everyone sees four posts aged 1, 2, 4 and 5 ticks. A route of 0000 keeps all four sources local. In 1100 the two newest posts come from the other group. In 0011 the two oldest do. **M** averages the last two routes equally. They match 0000 on how many posts consecutive panels share. We ran all sixteen routes with each response rule and a private-only control O with social pressure set to zero.

The primary opening gives one voter an Alex vote and leaves eleven blank. Split distributes five votes per side and two blanks at random. A hit requires everyone to name the same nonblank target after a completed tick at least once through tick 120. Voting continues after a hit. All rates below use all worlds, including misses.

## Two comparisons answer different questions

**Does social pressure matter?** With opposing directions and convex response, the paired private-only control recorded zero hits in 32,768 worlds in each main opening. M exceeded it by 70.35 and 70.44 percentage points (L264). Under linear response the gains were 9.71 and 9.60 points (L263). A zero count in this sample leaves room for a rare event.

**Does contact across groups add anything when voters already respond to local votes?** Convex M exceeded local voting by **19.98 points [17.54, 22.41]** in primary and **19.81 [17.38, 22.24]** in split (L259). Linear response gained only 2.13 and 1.91 points (L258 refuted), even as opposition between the named groups fell by 13.40 and 13.81 points (L273). Removing opposition and producing unanimity are different outcomes.

## A larger gain can coexist with less agreement

Switching from shared to opposing directions **reduced** convex hit rates even on the connected routes. All rows below are in percentage points with simultaneous 95% intervals.

| Change | Primary | Split |
| --- | ---: | ---: |
| Loss under local voting | 17.55 [15.12, 19.98] | 16.69 [14.26, 19.12] |
| Loss under M | 9.55 [7.11, 11.98] | 9.64 [7.21, 12.07] |
| Additional advantage of M over local voting | 8.00 [3.14, 12.87] | 7.05 [2.18, 11.91] |

The loss under M exceeds the five-point equivalence margin, refuting L289. Both interaction intervals are positive, but both include gains smaller than five points. **L294 stays unresolved.** The interval for this difference of two effects has twice the ordinary radius. All differences use unrounded rates.

### How much agreement lasted?

With opposing directions and convex response, **49.42%** of primary worlds under M sustained unanimity for at least seven consecutive ticks, compared with 33.79% locally. For split the rates were 49.45% and 34.29%. Both gains cleared five points (L269). Only 14.05% and 13.81% under M were unanimous at tick 120. The final-tick gains of 5.80 and 5.71 points have lower limits below five and carry no claim ID. A seven-tick spell can end well before the final vote.

### Mixing can matter even with two disconnected groups

Route 1001 forms two disconnected sets, each with three voters from each named group. Under shared evidence the [odd-date relabeling](c3i.md#sixteen-routes-form-eight-symmetry-pairs) preserves the whole-group law in the two main openings. Under opposing evidence the same swap moves voters between different signal environments.

With opposing evidence, 1001 exceeded 0000 by **7.78 [5.35, 10.21]** and **7.56 [5.13, 9.99]** points under convex response (L279). The actual disconnected sets opposed each other at least once in 58.37% and 60.53% of worlds. The original named groups never did in this sample. Labels hide that division. The three connected routes matched to 1001 on timing, cross-group count and adjacent overlap added a further 12.38 and 12.92 points on average (L284). Changing a route also alters feedback paths, so these estimates apply to the specified assignments.

## What the independent case checks

Two independent fair directions agree half the time in expectation. When they agree, the independent trajectory matches the shared trajectory ballot for ballot given the same draws. Otherwise it matches the opposing trajectory. We simulated it directly and checked every ballot. The counts below describe the same worlds reused across all rules and routes.

| Opening | Same direction | Different directions |
| --- | ---: | ---: |
| Primary | 16,220 | 16,548 |
| Split | 16,495 | 16,273 |
| Opposed start | 16,335 | 16,433 |

The independent hit probability is exactly the midpoint of the two extremes in the population. Across the sampled cells the largest absolute [departure from that midpoint](../c3j/mixture.csv) was 0.39 percentage points. L254 passes on the sampled independent arm. The mixture identity limits how much additional evidence that provides.

The **opposed start** assigns every A voter to Alex and every B voter to Casey at the outset. It is distinct from opposing evidence, which controls private signs throughout the run. With both present, the convex gain for M over local voting was 25.85 [23.42, 28.28] points. The stress test does not score any prediction.

## Registered results

**13 reproduced, 33 refuted and 4 unresolved.** The open predictions concern the reduction in opposition under diminishing response (L272), equivalence of the two extreme environments under linear response (L288) and the interaction under linear and convex responses (L293 and L294). Three reproductions are equivalences for U, W and T. Under opposing directions their M hit rates are all below 2% in both main openings. An absolute five-point band allows large relative changes at such low rates.

All 284 earlier claim records are unchanged. The intervals cover Monte Carlo uncertainty for this synthetic model. The experiment can establish that the assigned rules produce agreement under conflicting evidence. It cannot establish human imitation, victim selection, the truth of G4 or peace after expulsion.

<!-- C3j tables -->

### Unanimity under each evidence environment

Entries give the gain in percentage points for M over local voting, with simultaneous 95% intervals. M averages routes 1100 and 0011. The opposed start is a stress test.

| Opening | Response | Shared | Independent | Opposing |
| --- | --- | ---: | ---: | ---: |
| primary | Sign (U) | 0.05 [−2.38, 2.48] | 0.01 [−2.42, 2.44] | 0.02 [−2.41, 2.45] |
| primary | Diminishing (W) | 0.35 [−2.08, 2.79] | 0.28 [−2.16, 2.71] | 0.29 [−2.15, 2.72] |
| primary | Linear (R) | 1.89 [−0.54, 4.32] | 2.21 [−0.22, 4.64] | 2.13 [−0.30, 4.56] |
| primary | Convex (V) | 11.97 [9.54, 14.41] | 16.38 [13.95, 18.82] | 19.98 [17.54, 22.41] |
| primary | Threshold (T) | 0.10 [−2.33, 2.54] | 0.09 [−2.34, 2.52] | 0.04 [−2.39, 2.47] |
| split | Sign (U) | 0.03 [−2.40, 2.46] | −0.02 [−2.45, 2.42] | −0.02 [−2.45, 2.42] |
| split | Diminishing (W) | 0.35 [−2.08, 2.78] | 0.32 [−2.11, 2.75] | 0.30 [−2.13, 2.73] |
| split | Linear (R) | 1.61 [−0.83, 4.04] | 1.60 [−0.83, 4.03] | 1.91 [−0.52, 4.35] |
| split | Convex (V) | 12.76 [10.33, 15.19] | 16.04 [13.61, 18.48] | 19.81 [17.38, 22.24] |
| split | Threshold (T) | 0.10 [−2.33, 2.53] | −0.00 [−2.43, 2.43] | −0.03 [−2.46, 2.41] |
| opposed | Sign (U) | 0.01 [−2.42, 2.44] | −0.00 [−2.44, 2.43] | 0.04 [−2.39, 2.48] |
| opposed | Diminishing (W) | 0.49 [−1.94, 2.93] | 0.47 [−1.96, 2.90] | 0.39 [−2.04, 2.82] |
| opposed | Linear (R) | 2.29 [−0.14, 4.72] | 2.29 [−0.14, 4.73] | 2.15 [−0.28, 4.58] |
| opposed | Convex (V) | 22.12 [19.69, 24.55] | 23.97 [21.54, 26.41] | 25.85 [23.42, 28.28] |
| opposed | Threshold (T) | 0.02 [−2.42, 2.45] | 0.03 [−2.40, 2.46] | 0.12 [−2.31, 2.55] |

### Under opposing directions

M against the private-only control on hits, then M against local voting on seven-tick spells, final agreement and the reduction in named opposition. All entries are percentage points.

| Opening | Rule | Pressure | Sustained | Terminal | Opposition reduction |
| --- | --- | ---: | ---: | ---: | ---: |
| primary | U | 0.37 [−2.06, 2.80] | 0.00 [−2.43, 2.43] | 0.00 [−2.43, 2.43] | 0.54 [−1.89, 2.98] |
| primary | W | 1.84 [−0.59, 4.27] | 0.00 [−2.43, 2.43] | −0.00 [−2.44, 2.43] | 2.73 [0.29, 5.16] |
| primary | R | 9.71 [7.28, 12.14] | 0.04 [−2.39, 2.48] | 0.04 [−2.39, 2.47] | 13.40 [10.97, 15.83] |
| primary | V | 70.35 [67.92, 72.78] | 15.63 [13.19, 18.06] | 5.80 [3.36, 8.23] | 67.97 [65.54, 70.40] |
| primary | T | 0.90 [−1.53, 3.34] | 0.00 [−2.43, 2.43] | 0.00 [−2.43, 2.44] | 1.62 [−0.81, 4.05] |
| split | U | 0.34 [−2.09, 2.77] | 0.00 [−2.43, 2.43] | 0.00 [−2.43, 2.44] | 0.48 [−1.95, 2.91] |
| split | W | 1.73 [−0.70, 4.16] | −0.01 [−2.44, 2.42] | 0.00 [−2.43, 2.44] | 2.87 [0.44, 5.30] |
| split | R | 9.60 [7.17, 12.03] | 0.06 [−2.37, 2.49] | 0.02 [−2.42, 2.45] | 13.81 [11.38, 16.24] |
| split | V | 70.44 [68.01, 72.87] | 15.16 [12.73, 17.59] | 5.71 [3.28, 8.14] | 69.40 [66.97, 71.84] |
| split | T | 0.92 [−1.51, 3.35] | 0.00 [−2.43, 2.43] | −0.00 [−2.43, 2.43] | 1.50 [−0.93, 3.94] |

### Claim decisions

Both main openings must pass. MatchedLoss uses the five-point equivalence band. All other rows require a five-point minimum. Stated means unresolved.

| Test | U | W | R | V | T |
| --- | --- | --- | --- | --- | --- |
| shared · Matched | L246 refuted | L247 refuted | L248 refuted | L249 reproduced | L250 refuted |
| independent · Matched | L251 refuted | L252 refuted | L253 refuted | L254 reproduced | L255 refuted |
| opposing · Matched | L256 refuted | L257 refuted | L258 refuted | L259 reproduced | L260 refuted |
| opposing · Pressure | L261 refuted | L262 refuted | L263 reproduced | L264 reproduced | L265 refuted |
| opposing · Sustained | L266 refuted | L267 refuted | L268 refuted | L269 reproduced | L270 refuted |
| opposing · Opposition | L271 refuted | L272 stated | L273 reproduced | L274 reproduced | L275 refuted |
| opposing · Mixing | L276 refuted | L277 refuted | L278 refuted | L279 reproduced | L280 refuted |
| opposing · Reach | L281 refuted | L282 refuted | L283 refuted | L284 reproduced | L285 refuted |
| MatchedLoss | L286 reproduced | L287 reproduced | L288 stated | L289 refuted | L290 reproduced |
| Interaction | L291 refuted | L292 refuted | L293 stated | L294 stated | L295 refuted |

<!-- End C3j tables -->

## Exploratory checks after review

The [recount](../c3j/followups.py) uses only archived worlds. [Counts for all five rules](../c3j/followups.json) are available. These descriptive checks focus on convex response. None changes a registered decision.

### Do the two chosen routes represent the other connected routes?

Under opposing evidence all fourteen connected routes increased the observed hit rate over 0000. The smallest gain came from 0100 in both openings, the largest from 1111. The range was **17.76 to 21.67 points** in primary and **18.06 to 21.88** in split. This comparison covers the tested network and timing only. The registered interval for the mean of two routes does not cover all fourteen individually.

### Which local failures became hits?

For each of 32,768 worlds compare 0000 separately with 1100 and 0011 under opposing evidence. The two comparisons reuse a world. A gain means only the connected route hit. A loss means only the local route hit.

| Opening | Gained | Lost | Net gain in points | Share of gains where the local groups opposed each other |
| --- | ---: | ---: | ---: | ---: |
| Primary | 32.80% | 12.83% | +19.98 | 90.14% |
| Split | 32.84% | 13.03% | +19.81 | 90.95% |

The high share partly reflects how often local failures already featured opposition (87.08% and 87.99%). Among those failures the connected routes reached unanimity in 68.42% and 68.75% of comparisons, versus 50.45% and 50.13% among local failures without opposition. These are comparisons across paired histories. They do not show that opposition itself caused a transition. Differences use unrounded rates.

### When both environments converge, do they select the same target?

Hold the route fixed and change shared evidence to opposing evidence. Among the world and route pairs in which both runs hit, the first unanimous target changed in **14,241 of 38,925 (36.59%)** in primary and **14,276 of 39,026 (36.58%)** in split. This pools eligible comparisons from 1100 and 0011. These switch rates depend on sharing the same opening, group A direction, signal correctness draws and ballot uniforms across environments. They describe sensitivity to the assigned change in group B's direction. They are distinct from switching targets during a single run.

## Reproduction

[Implementation](https://github.com/weklund/mimetic-lab/commit/9d0ad7abd8a599a1d58db96fd1a2e19a75cfd24f) · [Archived trials](https://github.com/weklund/mimetic-lab/commit/138d91edea72cb410ff1c9bb31b712b0bdf584db) · [Cell rates](../c3j/rates.csv) · [All 405 intervals](../c3j/effects.csv) · [Independent reconstruction](../c3j/audit.py)

Use Python 3.12 and the [pinned packages](../e2/requirements.txt) from the repository root.

```sh
python -m unittest eval.c3j.test_c3j -v
for rule in U W R V T
do
  python -m eval.c3j --replay --rule "$rule"
  python -m eval.c3j.audit --rule "$rule"
done
python -m eval.c3j.report --check
python -m eval.c3j.followups --check
```

All 765 cells, 25,067,520 histories, 6,016,204,800 ballots and 50 decisions were checked. The replay compares regenerated files after decompression. The separate audit uses the C3i voter graph reconstruction, scalar cutoffs and a roster of twelve voters. It verifies the opening and sign bytes, full ballot hashes, per-world events, mixture membership, tick curves and contrasts formed within each world. The sampling unit is the paired world. No departures from the registered protocol.

The [data directory](../c3j/) has one JSON summary, tick CSV and gzip event archive per rule. In each archive read primary, split and opposed start in order. Each opening begins with 32,768 rows of twelve signed opening bytes, then two separate signed vectors of length 32,768 for the independent directions A and B. Read O then 0000 through 1111 in binary order. For each, read shared, independent and opposing, each with 32,768 six-byte rows.

Bytes one through five store first times of a hit, named opposition, internal A agreement, internal B agreement and opposition of the two actual components. A miss is 121 and an inapplicable component measure is 255. In the final byte, bits zero through six mark first Alex, first Casey, first target aligned with group A, sustained agreement, terminal agreement, terminal opposition and first target aligned with group B. Hashes cover the 32,768 by 240 signed ballots in row order with A then B per tick. CSV rates are percentages and differences are percentage points. M is a derived average.

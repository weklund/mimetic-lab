# C3i · The Divided Crowd

[Milestone 27](https://github.com/weklund/mimetic-lab/milestone/27) · [Published preregistration](https://github.com/weklund/mimetic-lab/commit/6d13b3067b1a567aab7792703e12695b3c627edb) · [Design](c3i-design.md) · [Claim map](../../claims/claims.yaml) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66)

**Under the model’s convex response rule, giving each voter one recurring source from the other group increased whole-group unanimity by 12.40 percentage points in the primary opening and 12.68 in split.** All four placements cleared the five-point mark. When we held the number of cross-group sources at two, routes connecting everyone outperformed a route that still split voters into two sets by 12.29 and 12.77 points. The other four response families fell short of the five-point mark on both registered comparisons.

## How the experiment works

[C3h](c3h.md) found a large difference when both display timing and the paths between voters changed. To hold time fixed here, two groups of six each update one person simultaneously. Each voter sees four posts aged **1, 2, 4 and 5 ticks**. A tick produces two posts of the same age. We choose which group supplies each one. Every fully observed post reaches four different people. Both panels keep the same total weight of seven. Both decisions use only earlier ticks.

A route such as **1100** reads from left to right in age order. A one takes the post from the other group and a zero takes the local post. Both groups use the same route. We tested [all sixteen](../c3i/routes.csv). One cross-group source means a recurring cross-group input to **each** voter. All routes use the same two groups and the same clock.

A hit means that all twelve name the same nonzero target after a completed tick at least once by tick 120. Opposition requires the two named groups to agree internally on opposite targets at the same tick. A world can experience both events in either order. The primary start has one Alex vote. The split start randomly places five votes per side and two blanks. The stress test starts with six votes for Alex in A and six for Casey in B. Initial states do not count as outcomes. All twelve share a latent signal direction, so they can agree even without contact.

## Two cross-group sources can leave the population divided

![Possible paths to A0 under two routings with the same number of cross-group inputs. The two connected sets under 1001 each contain three people from A and three from B.](../c3i/reach.svg)

With **1001** every voter sees the other group at ages one and five. Both ages are odd. Each cross-group step also changes the parity of the slot number. Local steps at two and four preserve it. This leaves A0, A2, A4, B1, B3 and B5 together, with no path to the other six. Under **1010** all twelve can reach one another.

This affects how we count opposition. Under 1001 with convex response and the primary opening, **zero** of 32,768 worlds saw the named groups A and B opposing one another. Yet the actual connected sets opposed one another at least once in **16,641 worlds (50.78%)**. In split the corresponding counts were 1 and 17,296. Measuring only the original labels would hide almost all of this division.

The registered **Reach** comparison averages 1010, 0101 and 0110 against 1001. All four routes have two cross-group sources and share zero posts on successive panels within a group. Under convex response, the 95% simultaneous intervals for the gain were [9.89, 14.70] points in primary and [10.37, 15.18] in split. L229 reproduced. The change of routing also changes who is influential at each age and which paths return to a voter. This identifies effects of these assignments. It cannot establish a general effect of reachability alone.

## Lowest qualifying contact level on the tested grid

We compared one through four recurring cross-group sources per voter on each update against zero (0000). For convex response the lowest tested count whose average gain cleared five points was **one**. One was also the lowest count at which every connected placement passed. The weakest individual lower bound across the two openings was 8.89 points. For U, W, R and T no count cleared either criterion. These thresholds refer to the tested routings, openings and time horizon. They imply neither monotonicity nor a necessary minimum for consensus. The [symmetry pairs](#sixteen-routes-form-eight-symmetry-pairs) show how the same process can occur at different counts.

Moving from one cross-group source on average to four changed the convex hit rate by only 0.12 points [−2.28, 2.53] in primary and 0.39 [−2.02, 2.80] in split. All five Extra comparisons met the ±5 equivalence criterion. Extra compares the one-source average directly with 1111. Across those two arms and both openings, hit rates were 0.60–0.72% for U, 3.27–3.53% for W and 1.72–1.79% for T. A five-point margin is wide at those rates. For V the corresponding rates range from 80.67% to 81.06%.

## Reducing opposition and reaching agreement

The registered **Matched** comparison averages 1100 and 0011 against the entirely local route 0000. These panels share two posts between successive turns within a group. **Opposition** reverses the subtraction to measure how much less often the named groups ever oppose one another.

- With linear response, opposition fell by 7.57 points in primary and 7.83 in split. Hits rose by just 1.81 and 1.65 points. L233 reproduced and L223 was refuted. A five-point decline in opposition need not produce a five-point increase in agreement.
- With convex response, opposition fell by 50.38 and 52.92 points. Hits rose by 11.79 and 12.10. From the opposed start, the gain in hits was 21.65 points [19.24, 24.05]. Only V cleared the five-point hit threshold on that stress test.
- Under 0000 in primary, 68.39% of convex worlds hit at some point. Only 15.82% were unanimous at tick 120. The registered hit records a visit to agreement. It does not imply lasting consensus.

## Controls and the change of clock

The [clock comparison](../c3i/clock.json) reuses the earlier C3h inputs only for validation. Delays of 1, 2, 4 and 5 within a group correspond to 2, 4, 8 and 10 in the former alternating order. Interleaving the two 0000 ballots reproduces **all ten C3h ballot hashes**. C3i measures agreement after both votes. This missed 91 of 11,287 earlier convex hits in primary and 82 of 11,218 in split. The corresponding linear counts were 303 of 2,457 and 293 of 2,564. The new estimates use fresh worlds and compare every route on the same clock.

Swapping groups at odd dates, including the draws, interchanges local and cross-group sources at odd ages. [Fixed input checks](../c3i/control.py) verified this identity for all 80 rule and routing combinations. It maps 0000 to 1001, explaining why their whole-group hit probabilities agree in distribution under primary and split. Neither the named groups nor the opposed start are invariant under that relabeling. The no-influence control recorded 2 primary hits, 0 split and 3 opposed.

## Exploratory checks after review

These [recounts](../c3i/followups.py) use the original draws. [All five families](../c3i/followups.json) are available. The registered decisions below are unchanged.

### Gains and losses can cancel

For each world, compare each one-source placement with 1111 using identical private signals and ballot draws. Average the four comparisons equally. A gain means only 1111 hit, a loss means only the one-source route hit. Under convex response we found the following.

| Opening | Gained | Lost | Changed | Net difference in points |
| --- | ---: | ---: | ---: | ---: |
| Primary | 12.67% | 12.55% | 25.21% | +0.12 |
| Split | 12.83% | 12.44% | 25.27% | +0.39 |

Rounding is separate in each column. About one in four **world and placement pairs** changed hit status despite the small net difference. The switch rate depends on the shared draws used to couple routes. Each opening still contains 32,768 independent worlds.

### How long did agreement last?

Moving from 0000 to the average of the four one-source routes gave these convex gains in percentage points. All three measures use all worlds as the denominator.

| Opening | Ever unanimous | Seven consecutive ticks at any time | Unanimous at tick 120 |
| --- | ---: | ---: | ---: |
| Primary | +12.40 | +11.23 | +4.79 |
| Split | +12.68 | +12.08 | +5.15 |

The gain carries over to an uninterrupted spell of seven ticks. The smaller final-tick gain leaves open how often a spell breaks and later reforms. Only the ever-hit column here was scored.

### Sixteen routes form eight symmetry pairs

Swapping the groups on odd dates toggles the first and last bits. For primary and split, the shared latent direction and the opening laws survive the swap. Each pair therefore has the same distribution of whole-group agreement histories. Examples include 0000 and 1001, 0100 and 1101, and 1111 and 0110. Even one and three cross-group inputs can describe the same process after relabeling. The count alone cannot identify the mechanism.

The swap maps Reach’s three connected routes to 0011, 1100 and 1111, and its control to 0000. Thus **in expectation** Reach equals two thirds of Matched plus one third of the 1111 gain over 0000. These comparisons share information. They cannot serve as independent replications. The implied convex gains are 12.04 and 12.43 points versus 12.29 and 12.77 measured directly. The archived routes reuse draws in their original order, so exact equality of the sample estimates is not required. The identity need not hold for named opposition, the opposed opening or signals tied to different group directions.

## Registered results

**11 reproduced and 19 refuted. None unresolved.** Six reproductions were under V, two under R and one each under U, W and T. Five of the eleven were equivalence tests. A failed minimum rules out the specified gain under these assumptions and can still allow smaller positive effects. All 254 earlier claims are unchanged. This experiment measures synthetic voting under assigned information paths. It offers no evidence of human behavior or the truth of G4.

Each comparison uses 32,768 independent paired worlds per opening. Signals and within-rule ballot draws are shared across routes. We used simultaneous two-sided 95% Hoeffding intervals across all 330 estimates with Bonferroni correction. Each half-width is 2.406 points. A minimum needs the entire interval at or above five points in every required opening. Equivalence needs all intervals inside [−5,5]. A single interval entirely on the wrong side refutes a claim. Decisions use unrounded values. The bounds cover simulation uncertainty conditional on the model.

[Every route and opening](../c3i/comparisons.csv) includes raw hit rates, gains over 0000, opposition, opposition without a hit, both groups reaching internal agreement at some time, terminal agreement and sustained hits. Connected-set opposition is defined only for the two disconnected routes. Sustained means a hit followed by six further unanimous ticks at least once.

<!-- C3i tables -->

### Contact levels

The baseline column is a hit percentage for 0000. The next four columns give changes in percentage points from that baseline. Two averages the five connected two-cross routes. Four is 1111. The last column compares Four with One directly.

| Start | Rule | Baseline % | One | Two | Three | Four | Extra |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| primary | U | 0.57 | 0.05 | 0.06 | 0.03 | 0.03 | −0.02 |
| primary | W | 2.95 | 0.43 | 0.41 | 0.39 | 0.58 | 0.15 |
| primary | R | 13.61 | 1.76 | 1.87 | 1.68 | 2.70 | 0.94 |
| primary | V | 68.39 | 12.40 | 11.98 | 11.56 | 12.52 | 0.12 |
| primary | T | 1.66 | 0.14 | 0.09 | 0.08 | 0.13 | −0.00 |
| split | U | 0.59 | 0.08 | 0.09 | 0.06 | 0.13 | 0.05 |
| split | W | 2.90 | 0.37 | 0.41 | 0.33 | 0.63 | 0.26 |
| split | R | 13.42 | 1.85 | 1.80 | 1.70 | 2.29 | 0.44 |
| split | V | 67.99 | 12.68 | 12.16 | 12.22 | 13.07 | 0.39 |
| split | T | 1.57 | 0.14 | 0.13 | 0.07 | 0.17 | 0.03 |
| opposed | U | 0.57 | 0.06 | 0.05 | 0.04 | 0.08 | 0.02 |
| opposed | W | 2.74 | 0.45 | 0.46 | 0.41 | 0.51 | 0.06 |
| opposed | R | 13.39 | 2.04 | 2.09 | 1.86 | 2.54 | 0.50 |
| opposed | V | 58.30 | 22.30 | 22.04 | 21.81 | 22.49 | 0.19 |
| opposed | T | 1.70 | 0.03 | 0.05 | 0.01 | −0.03 | −0.06 |

### Registered comparisons with equal adjacent overlap

Matched and Reach give changes in whole-group hits. Opposition gives the fall in opposing named groups. All entries are percentage points with simultaneous 95% intervals.

| Start | Rule | Matched | Reach | Opposition |
| --- | --- | ---: | ---: | ---: |
| primary | U | 0.04 [−2.36, 2.45] | 0.12 [−2.29, 2.53] | 0.26 [−2.15, 2.66] |
| primary | W | 0.33 [−2.07, 2.74] | 0.40 [−2.01, 2.80] | 1.45 [−0.96, 3.86] |
| primary | R | 1.81 [−0.60, 4.21] | 2.23 [−0.17, 4.64] | 7.57 [5.16, 9.98] |
| primary | V | 11.79 [9.38, 14.20] | 12.29 [9.89, 14.70] | 50.38 [47.98, 52.79] |
| primary | T | 0.08 [−2.33, 2.49] | 0.07 [−2.34, 2.47] | 0.72 [−1.68, 3.13] |
| split | U | 0.05 [−2.36, 2.46] | 0.16 [−2.25, 2.56] | 0.29 [−2.12, 2.69] |
| split | W | 0.38 [−2.02, 2.79] | 0.33 [−2.08, 2.74] | 1.48 [−0.93, 3.88] |
| split | R | 1.65 [−0.76, 4.06] | 2.05 [−0.36, 4.46] | 7.83 [5.42, 10.24] |
| split | V | 12.10 [9.70, 14.51] | 12.77 [10.37, 15.18] | 52.92 [50.51, 55.33] |
| split | T | 0.09 [−2.32, 2.50] | 0.24 [−2.17, 2.65] | 0.88 [−1.53, 3.29] |
| opposed | U | 0.04 [−2.36, 2.45] | 0.07 [−2.34, 2.48] | 13.19 [10.79, 15.60] |
| opposed | W | 0.38 [−2.02, 2.79] | 0.34 [−2.07, 2.74] | 27.78 [25.37, 30.18] |
| opposed | R | 1.73 [−0.68, 4.14] | 1.96 [−0.44, 4.37] | 49.90 [47.49, 52.30] |
| opposed | V | 21.65 [19.24, 24.05] | 12.83 [10.42, 15.24] | 90.13 [87.72, 92.54] |
| opposed | T | −0.01 [−2.42, 2.39] | 0.21 [−2.19, 2.62] | 21.53 [19.13, 23.94] |

### Claim decisions

The first four tests and Extra require primary and split separately. The fifth tests Matched from the opposed start alone. Extra uses the ±5 band. All other tests use a five-point minimum.

| Rule | One | Matched | Reach | Opposition | Opposed start | Extra |
| --- | --- | --- | --- | --- | --- | --- |
| U · Sign | L216 refuted | L221 refuted | L226 refuted | L231 refuted | L236 refuted | L241 reproduced |
| W · Diminishing | L217 refuted | L222 refuted | L227 refuted | L232 refuted | L237 refuted | L242 reproduced |
| R · Linear | L218 refuted | L223 refuted | L228 refuted | L233 reproduced | L238 refuted | L243 reproduced |
| V · Convex | L219 reproduced | L224 reproduced | L229 reproduced | L234 reproduced | L239 reproduced | L244 reproduced |
| T · Threshold | L220 refuted | L225 refuted | L230 refuted | L235 refuted | L240 refuted | L245 reproduced |

<!-- End C3i tables -->

## Reproduction and data

[Implementation before sampling](https://github.com/weklund/mimetic-lab/commit/4087865af7c6d9e64ee95b565095d2f7a3da6ad4) · [Registered results](https://github.com/weklund/mimetic-lab/commit/c8985d24de210838a1718d5676983c54ac46f2fd) · [Independent reconstruction](../c3i/audit.py)

Use Python 3.12 and the [pinned dependencies](../e2/requirements.txt) from the repository root.

```sh
python -m eval.c3i.routes
python -m unittest eval.c3i.test_c3i -v
python -m eval.c3i.control
python -m eval.c3i.followups --check
for rule in U W R V T
do
  python -m eval.c3i --replay --rule "$rule"
  python -m eval.c3i.audit --rule "$rule"
done
python -m eval.c3i.illustrate --check
```

[Sign U](../c3i/U.json) includes control O. [Diminishing W](../c3i/W.json) · [Linear R](../c3i/R.json) · [Convex V](../c3i/V.json) · [Threshold T](../c3i/T.json). The JSON records all cell counts, hashes, intervals, minimum counts and decisions. The [data directory](../c3i/) includes per-tick CSV curves and gzip event records for each rule.

In each binary file, the openings are primary, split, opposed. Each starts with 32,768 rows of twelve signed opening bytes. Control O comes first in U. The sixteen routes follow in binary order. Every cell contains 32,768 six-byte rows. The first five bytes are first times of whole-group agreement, named opposition, A unanimity, B unanimity and opposition of the actual connected sets. A miss is 121 and an inapplicable component measure is 255. Bits zero through five of the last byte mark first Alex, first Casey, alignment with the latent side, sustained hit, terminal agreement and terminal opposition.

Each SHA-256 covers the full 32,768 by 240 signed ballot matrix in row order with A then B per tick. The independent implementation reconstructs graph edges with voter IDs and checks reachability with NetworkX, regenerates choices with scalar probability cutoffs, recomputes every event and curve and forms paired differences before averaging. All 1,911,029,760 ballots in 7,962,624 histories were verified. No registered rule changed.

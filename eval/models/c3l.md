# C3l · The Power of Dissent

[Milestone 30](https://github.com/weklund/mimetic-lab/milestone/30) · [Preregistration](c3l-design.md) · [Claim map](../../claims/claims.yaml) · [Priority 2](https://github.com/weklund/mimetic-lab/issues/66)

**A lone reversal made it much harder for the crowd to settle on the original target again under convex response. Most of that difference appeared as no agreement by tick 60.** When the same voter switched from abstaining to naming the alternative, the probability that the original target came first fell by **20.16–21.29 percentage points**. The alternative gained **3.98–4.34 points**. The remaining **16.18–16.97 points** went to no return within the observation window.

![Percent of paired worlds reaching each first unanimous target under convex response](../c3l/dissent.svg)

These ranges span two voters on two connected routes. For example, on route 1100 when B abstained, 65.92% returned first to the original, 5.07% switched first and 29.01% remained without a return. When B reversed, those figures were 44.87%, 9.41% and 45.73%. For every paired world, the loss in the original-first indicator equals the gains in the other two indicators. The identity holds exactly before rounding. Dividing the net increase in no return by the net loss of original returns gives **79.4–80.3%** across the four comparisons. That ratio is descriptive. It does not classify individual paths or establish permanent disagreement.

As in [L9](first-stone.md), dissent here means an assigned change in a public vote. A reversal redirects the accusation to another target. It tells us nothing about innocence, a defense of the accused or a willingness to face retaliation. The model gives the crowd no way to punish a dissenter.

## What changed since C3k?

[C3k](c3k.md) observed spontaneous departures. A reversal was rare. The group whose evidence opposed the target supplied more of the departures. Comparing observed reversals with observed blanks could mix the effect of changing the vote with who made the change.

Here every trial starts with twelve votes for one target. A's private evidence tends to support it. B's tends to favor the alternative. Assign one public ballot in each group at tick zero. **K** keeps the original target, **Z** abstains and **R** reverses. The first letter is A's vote. For instance, ZK and RK change only A's vote. The pair stays on the roster until both voters come up again at tick six. All subsequent private signals and ballot draws are shared across the nine assignments and three routes within a rule. Each group updates one voter per tick. Both read the previous roster.

The connected routes exchange the two newest visible posts (1100) or the two oldest (0011). The local route (0000) is diagnostic. Every rate uses all 65,536 worlds for its cell. For a forced break the earliest possible return to the original is tick six. Two simultaneous reversals can establish unanimity for the alternative by tick five. KK may already be unanimous at tick one. Only **ever reaching the alternative**, including after first returning to the original, enters a scored comparison with KK.

## What the tests resolve

- **Timing and return.** Under convex response, replacing a solo blank with a reversal reduced original-first returns by 24.95–25.33 points through tick 12 and 20.16–21.29 through tick 60. Early, Loss and Unsettled cleared the five-point minimum. The other four rules had much lower absolute return rates and none cleared that minimum. For example, on route 1100 the original came first after A abstained in 0.14% of worlds for U, 0.79% for W, 5.39% for R and 0.39% for T. For these four, the largest observed Loss on a connected route was 1.34 points.
- **Target and voter.** The four convex Redirect intervals all exclude zero and include five. L335 remains open. A reversal by B instead of A changed alternative-first returns by +0.02 and −0.03 points. The five-point advantage predicted by Alignment failed. A higher chance of **being** the dissenter in C3k gives little guidance about the impact of **assigning** dissent here.
- **Two reversals.** A second reversal raised alternative-first returns by 6.43–6.58 points. Every corresponding lower limit fell short of five. The effect on ever reaching the alternative from one reversal versus KK also straddled five. L350 and L355 remain open.
- **Equal initial sums.** A reversal paired with a retained vote and two blanks both sum to zero. Under convex response, the first pair reduced original-first returns by 6.47–7.06 points relative to two blanks. Three of the four intervals lay wholly below −5, refuting L360. The other four rules met the registered equivalence criterion. Equal sums can expose later voters to different information. This comparison alone does not identify which later exposures matter.

**Seven predictions reproduced, 30 were refuted and three remain stated.** Refutation of a minimum means at least one required comparison fell short even at its upper limit. Each case of equivalence required all four intervals to fit inside ±5 points. A stated verdict leaves the registered question unresolved. The contrasts are dependent, including the exact identity Loss = Redirect + Unsettled.

[All 135 cell counts and rates](../c3l/cells.csv) · [All 225 paired estimates, limits and numerical predictions](../c3l/intervals.csv) · [Definitions and directions](c3l-design.md#predictions)

<!-- C3l tables -->

### Which predictions held?

| Question | Sign U | Diminishing W | Linear R | Convex V | Threshold T |
| --- | --- | --- | --- | --- | --- |
| Early | L322 refuted | L323 refuted | L324 refuted | L325 reproduced | L326 refuted |
| Loss | L327 refuted | L328 refuted | L329 refuted | L330 reproduced | L331 refuted |
| Redirect | L332 refuted | L333 refuted | L334 refuted | L335 stated | L336 refuted |
| Unsettled | L337 refuted | L338 refuted | L339 refuted | L340 reproduced | L341 refuted |
| Alignment | L342 refuted | L343 refuted | L344 refuted | L345 refuted | L346 refuted |
| Second | L347 refuted | L348 refuted | L349 refuted | L350 stated | L351 refuted |
| Ever | L352 refuted | L353 refuted | L354 refuted | L355 stated | L356 refuted |
| Balance | L357 reproduced | L358 reproduced | L359 reproduced | L360 refuted | L361 reproduced |

### How large were the effects under convex response?

Each entry gives the estimate and simultaneous 95% interval in percentage points. A favors the original and B favors the alternative. Alignment compares B with A once per route.

| Metric | 1100 A | 1100 B | 0011 A | 0011 B |
| --- | ---: | ---: | ---: | ---: |
| Early | 25.33 [23.67, 27.00] | 25.07 [23.40, 26.74] | 24.95 [23.28, 26.62] | 24.99 [23.32, 26.65] |
| Loss | 21.29 [19.62, 22.95] | 21.05 [19.39, 22.72] | 20.16 [18.50, 21.83] | 20.75 [19.09, 22.42] |
| Redirect | 4.32 [2.65, 5.99] | 4.34 [2.67, 6.00] | 3.98 [2.32, 5.65] | 4.09 [2.42, 5.75] |
| Unsettled | 16.97 [15.30, 18.63] | 16.72 [15.05, 18.38] | 16.18 [14.52, 17.85] | 16.67 [15.00, 18.33] |
| Alignment | — | 0.02 [-1.65, 1.69] | — | -0.03 [-1.70, 1.64] |
| Second | 6.58 [4.92, 8.25] | 6.56 [4.90, 8.23] | 6.43 [4.76, 8.10] | 6.46 [4.79, 8.13] |
| Ever | 5.43 [3.77, 7.10] | 5.47 [3.81, 7.14] | 5.20 [3.54, 6.87] | 5.17 [3.50, 6.84] |
| Balance | -6.47 [-8.14, -4.81] | -6.69 [-8.35, -5.02] | -6.71 [-8.37, -5.04] | -7.06 [-8.73, -5.40] |

### What happened after each assigned pair?

Convex response. Percent of all worlds. First original, first alternative and neither sum to 100% before rounding. Ever includes later switches. End refers only to tick 60. KK includes continued agreement from tick one.

| Route | Pair | Original first by 12 | Original first | Alternative first | Neither | Ever alternative | End original | End alternative |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1100 | KK | 93.34 | 96.42 | 0.52 | 3.05 | 4.57 | 14.42 | 2.13 |
| 1100 | ZK | 40.17 | 66.37 | 5.07 | 28.56 | 6.51 | 12.89 | 2.82 |
| 1100 | RK | 14.84 | 45.08 | 9.39 | 45.53 | 10.01 | 10.53 | 3.96 |
| 1100 | KZ | 39.31 | 65.92 | 5.07 | 29.01 | 6.53 | 12.92 | 2.85 |
| 1100 | KR | 14.24 | 44.87 | 9.41 | 45.73 | 10.05 | 10.59 | 3.99 |
| 1100 | ZZ | 22.72 | 51.55 | 8.19 | 40.26 | 9.07 | 11.28 | 3.68 |
| 1100 | RZ | 8.02 | 35.78 | 12.36 | 51.86 | 12.74 | 9.27 | 4.71 |
| 1100 | ZR | 7.84 | 35.82 | 12.28 | 51.90 | 12.68 | 9.30 | 4.79 |
| 1100 | RR | 2.96 | 27.20 | 15.97 | 56.83 | 16.15 | 7.92 | 5.65 |
| 0011 | KK | 93.14 | 96.06 | 0.54 | 3.40 | 4.48 | 13.58 | 2.05 |
| 0011 | ZK | 38.11 | 63.91 | 5.12 | 30.96 | 6.44 | 12.10 | 2.69 |
| 0011 | RK | 13.16 | 43.75 | 9.10 | 47.15 | 9.68 | 9.97 | 3.75 |
| 0011 | KZ | 38.63 | 64.14 | 4.99 | 30.87 | 6.33 | 12.18 | 2.66 |
| 0011 | KR | 13.65 | 43.39 | 9.07 | 47.53 | 9.65 | 10.02 | 3.72 |
| 0011 | ZZ | 22.23 | 50.45 | 7.84 | 41.71 | 8.66 | 10.74 | 3.37 |
| 0011 | RZ | 7.63 | 35.39 | 11.76 | 52.85 | 12.12 | 8.86 | 4.43 |
| 0011 | ZR | 7.70 | 35.04 | 11.90 | 53.05 | 12.26 | 8.85 | 4.41 |
| 0011 | RR | 2.82 | 26.65 | 15.53 | 57.81 | 15.70 | 7.48 | 5.37 |
| 0000 | KK | 93.03 | 95.71 | 0.27 | 4.03 | 2.13 | 11.77 | 0.99 |
| 0000 | ZK | 40.73 | 65.00 | 2.63 | 32.37 | 3.29 | 10.98 | 1.41 |
| 0000 | RK | 16.09 | 47.44 | 4.75 | 47.82 | 5.06 | 9.79 | 2.01 |
| 0000 | KZ | 34.42 | 55.29 | 2.43 | 42.28 | 2.97 | 9.44 | 1.26 |
| 0000 | KR | 10.03 | 31.61 | 3.94 | 64.45 | 4.14 | 6.77 | 1.65 |
| 0000 | ZZ | 21.90 | 46.23 | 4.34 | 49.44 | 4.69 | 8.80 | 1.79 |
| 0000 | RZ | 8.89 | 34.98 | 7.26 | 57.75 | 7.45 | 7.85 | 2.59 |
| 0000 | ZR | 6.52 | 27.40 | 6.47 | 66.13 | 6.61 | 6.28 | 2.33 |
| 0000 | RR | 2.80 | 21.82 | 10.67 | 67.51 | 10.75 | 5.59 | 3.38 |

### What did the numerical check say about the open predictions?

Ranges across the four required comparisons, in points. The model calculation uses the same mechanism with the private signals integrated out.

| Claim | Metric | Sample range | Calculated range |
| --- | --- | ---: | ---: |
| L335 | Redirect | 3.98 to 4.34 | 3.84 to 4.35 |
| L350 | Second | 6.43 to 6.58 | 6.18 to 6.41 |
| L355 | Ever | 5.17 to 5.47 | 4.98 to 5.48 |

<!-- End C3l tables -->

For L335 all four calculated effects are below five. For L350 all are above five. For L355 the smallest is about 4.98 points. Only the registered sampling intervals determine the verdicts. None of the 225 numerical contrasts fell outside its interval.

## Exploratory analyses after review

The [recount](../c3l/followups.py) uses the same archived worlds. The time bands and transition summaries were chosen after seeing the results. [Counts for every rule and route](../c3l/followups.json) include the three-by-three transition matrices at tick 60. Rows follow the blank outcome and columns the reversal outcome, each in original, alternative, neither order. These descriptions leave all registered decisions intact.

<!-- C3l followups -->

### When did the difference emerge?

Ranges in percentage points across both voters and both connected routes under convex response. Each comparison replaces a blank with a reversal.

| Tick | Drop in original first | Gain in alternative first | Gain in no return |
| ---: | ---: | ---: | ---: |
| 6 | 18.59–18.76 | 0.00–0.00 | 18.59–18.76 |
| 12 | 24.95–25.33 | 0.00–0.02 | 24.94–25.32 |
| 24 | 24.72–25.67 | 0.50–0.55 | 24.21–25.12 |
| 36 | 22.90–24.07 | 1.60–1.79 | 21.30–22.28 |
| 48 | 21.48–22.56 | 2.79–3.09 | 18.69–19.49 |
| 60 | 20.16–21.29 | 3.98–4.34 | 16.18–16.97 |

The gap in returns was already large at tick six. The alternative gained most of its ground later. These windows do not establish what happens after tick 60.

### Had the crowd ever agreed again, and did it agree at the end?

A reversal raised the probability of **no return through tick 60** by 16.18–16.97 points. It raised the probability of **no unanimity at tick 60** by only 1.07–1.23 points. A world can regain unanimity and lose it again by tick 60. The history of agreement retains a larger effect than the final snapshot.

### Where did the lost original returns go?

Restrict attention to paired worlds where the original came first under a blank and did not come first under reversal. The last column counts the reverse flow, where the original came first only under reversal.

| Route | Reversal | Lost original | To alternative | To neither | Neither share | Gained original |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1100 | RK | 14,532 | 2,579 | 11,953 | 82.25% | 582 |
| 1100 | KR | 14,392 | 2,614 | 11,778 | 81.84% | 594 |
| 0011 | RK | 13,734 | 2,328 | 11,406 | 83.05% | 519 |
| 0011 | KR | 14,130 | 2,353 | 11,777 | 83.35% | 529 |

Among these losses, **81.84–83.35%** went to neither and **16.65–18.16%** went to the alternative. The earlier 79.4–80.3% divides two net changes. This table tracks individual transitions under the chosen shared draws. Other ways of pairing the same marginal laws could give different transitions.

<!-- End C3l followups -->

## L321 · Where the first break comes from

The [Lean proof](../../lean/SackTheorem/FirstBreak.lean) concerns an **unforced** unanimous spell. Given the spell is unbroken, the two groups independently draw from fixed three-way laws. If they retain the original with probabilities p and q, the chance of surviving d more ticks is (pq)ᵈ. The first break at tick d+1 has mass (pq)ᵈ(1−pq). Survival and cumulative breaks always add to one, including when pq = 1.

At that same tick the A-only, B-only and joint factors multiplying (pq)ᵈ are (1−p)q, p(1−q) and (1−p)(1−q). With reversal probabilities a and b the solo reversal factors are aq and pb. The common time factor cancels at any finite deadline with positive conditioning mass. B therefore supplies p(1−q)/((1−p)q+p(1−q)) of solo departures and pb/(aq+pb) of solo reversals. The [14 axiom guards](../../lean/SackTheorem/FirstBreakAxiomAudit.lean) pin the standard three dependencies.

The theorem ends at the break. All four visible votes agree during the spell, so the Python model uses constant laws there. The calibration, implementation and subsequent dynamics remain computational claims.

## Numerical check and limits

The [backward calculation](../c3l/benchmark.py) integrates out the signs and uses C3k's one-step transition probabilities for the five most recent vote pairs. No ballot reads the departing sixth pair. From each of 59,049 states there are nine possible next pairs. Two transitions complete six identical nonblank pairs. For first returns both transitions stop the calculation. For ever reaching the alternative the calculation continues through a return to the original.

Weighting the eight assigned breaks by their unforced probabilities conditional on departure recovers [C3k's forward calculation](../c3k/benchmark.py) under opposing evidence for all 15 rule and route combinations. The maximum absolute discrepancy across the archived curves was below 4 × 10⁻¹⁶, against a tolerance of 10⁻¹⁰. The two calculations share a transition law. This checks internal consistency. It supplies no new empirical evidence.

All effects refer to **forcing a public vote in this process**. Motives, costs of dissent and beliefs about the vote are absent. The strong effect depends on the response function. Nothing here establishes how people behave, which victim a real group would select or what expulsion would do. G4 and [#66](https://github.com/weklund/mimetic-lab/issues/66) remain open.

## Reproduction and archive

[Registration before proof or trials](https://github.com/weklund/mimetic-lab/commit/994fc16ff526c38f77276192da6ba0b4c90ec5a4) · [Proof](https://github.com/weklund/mimetic-lab/commit/80da9f61af3bbfb0eaefb5a11e396c01d6f29079) · [Code before trials](https://github.com/weklund/mimetic-lab/commit/80813dc77fcb95d5d537510001bf7316be5c5f8a) · [Archive](https://github.com/weklund/mimetic-lab/commit/c69ed568d49aa62bdcff9c439b84e090e8432de5)

We knew C3k's results and numerical mechanism before registration. The new draws, interventions and decisions were prospective. Support and precision checks passed before the trials. The 225 simultaneous two-sided Hoeffding intervals use 65,536 independent worlds, paired within worlds, with a common Bonferroni radius of 1.666919 points. The 8,847,360 histories share randomness across assignments and routes. They contain 1,061,683,200 post-intervention ballots.

Use Python 3.12 with the [pinned dependencies](../e2/requirements.txt) from the repository root.

```bash
python -m unittest eval.c3l.test_c3l -v
for rule in U W R V T
do
  python -m eval.c3l --rule "$rule" --replay
  python -m eval.c3l.audit --rule "$rule"
  python -m eval.c3l.benchmark --rule "$rule" --check
done
python -m eval.c3l.report --check
python -m eval.c3l.followups --check
(cd lean && lake exe cache get && lake build)
```

Each [family archive](../c3l/) contains a JSON summary with SHA-256 hashes of the 120 subsequent signed ballots per world in row order, CSV curves for ticks 1 through 60, a compressed record and a numerical benchmark. Decompress the binary as signed bytes. Traverse 0000, 1100 and 0011 in order. Within each, traverse KK, KZ, KR, ZK, ZZ, ZR, RK, RZ and RR. Read two bytes for the forced pair followed by 65,536 triples giving first original time, first alternative time and final unanimous sign. Time 61 means no hit. Final zero means no unanimous target.

The [independent reconstruction](../c3l/audit.py) uses voter identities, graph edges and scalar probability cutoffs. It checks every ballot hash, event record, curve, terminal count, world-level partition, contrast and verdict. The replay also compares the regenerated JSON, CSV and uncompressed records. Use `--write` in place of `--replay` only to replace the archive. Run the numerical and report commands without `--check` to regenerate their outputs.

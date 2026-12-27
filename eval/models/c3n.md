# C3n · The Persistence of Target Identity

[Milestone 32](https://github.com/weklund/mimetic-lab/milestone/32) · [Preregistration](c3n-design.md) · [Claim map](../../claims/claims.yaml) · [Competing explanations](https://github.com/weklund/mimetic-lab/issues/66)

**The target shift outlasted the difference in division under convex response.** At ticks 109–120, four reversals by one voter increased the share of time unanimous for the alternative by **1.45–1.62 percentage points** compared with one reversal by the same voter on the same final date. Time unanimous for the original fell by **1.44–1.63 points**. The estimated change in division was under **0.01 points** in absolute value. By ticks 229–240 both target differences were below the registered one-point threshold.

Consider voter A on route 1100. In ticks 109–120 the roster spent about 85.7% of its time divided under either schedule. After one reversal, the original took 8.075% of the time and the alternative 6.254%. After four reversals those numbers were 6.445% and 7.878%. **Which target had more unanimous time changed, even though unanimity remained rare.**

![Changes in time unanimous for each target and time divided in three windows, with simultaneous intervals](../c3n/identity.svg)

## Four questions

### 1. Did repetition displace the original target?

Yes under V, the convex response. In the first two cycles after all interventions expired (ticks 36–47), time unanimous for the alternative rose by **4.52–5.09 points**. Original time fell by **3.05–3.50 points**. The remaining gain came from less time divided, a drop of **1.14–1.70 points**. The three outcomes exhaust the roster states, so their differences are dependent. Early division equivalence failed under V. The other four rules failed both target minima.

### 2. Did the shift persist when division became similar?

**Only V cleared the joint test.** For both voters on both connected routes, each early and late target shift exceeded one point, including the lower simultaneous bound. Every late division interval lay inside ±1 point. The bounds on division support the registered equivalence margin. The smaller observed differences are estimates, with limits reaching roughly ±0.13 points.

[C3m](c3m.md#exploratory-analyses-of-target-identity) suggested this comparison after its outcomes were known. We registered the finer one-point threshold for C3n because C3m suggested about a 1.5-point shift. Fresh worlds test that specific prediction. The earlier five-point decisions remain unchanged. The four other response rules also met late division equivalence but lacked the displacement required for persistence.

### 3. What remained at twice the horizon?

All five rules met equivalence for **each** target and for division in ticks 229–240. All five failed the two extended target minima. Only V had an established shift at the previous horizon that could fade. In V the alternative gain was **0.11–0.16 points** and the original loss was **0.12–0.15 points**. Their intervals excluded zero while fitting entirely inside the one-point band. A small residual is compatible with convergence at this resolution. The three windows cannot date the crossing or establish a permanent limit.

### 4. Did the same world favor the same target twice?

For each window take the first unanimous roster observed, including one already unanimous at the first tick. A window with no such roster contributes “neither.” Under V the probability of the alternative coming first in both windows rose by **2.11–2.53 points**. The probability of the original coming first in both fell by **1.74–2.07 points**. Both directional predictions remain unresolved for U, W, R and T. First hits in both windows were rare under these rules.

For example, on 1100 with voter A, the alternative came first in both windows in 8,507 of 262,144 worlds under four reversals and 1,883 under one. A rise in the chance of an early hit alone could increase this joint probability. We did not condition on an early hit. The windows may include a continuing run or many intervening switches. The [complete joint tables](../c3n/first-targets.csv) retain all nine combinations, including missing hits.

## Reading the tables

A voter in group A tends to favor the original privately and a voter in B the alternative. At tick zero both keep the original under L. Under P the named voter instead reverses then, again at 6 or 12, again at 18 or 24, and finally at 30. Under L the same voter reverses only at 30. Thus PAR − LAR compares four assignments with one for A, and PBR − LBR does so for B. All other ballots after tick zero follow the same voting rule. Both schedules share the final reversal. The last assigned vote leaves at tick 36.

- E spans ticks 36–47, L spans 109–120 and X spans 229–240. A window label L means late. An arm prefix L means one assignment at tick 30.
- A, O and D following a window identify time unanimous for the alternative, time unanimous for the original and time divided. A and D use four minus one. O uses one minus four so a loss is positive. The three states sum to one in each arm.
- AA and OO use the first target in E and L, with the same signs. N in the joint file means neither. A blank on the roster prevents unanimity. Each column uses every world.
- U is sign response, W diminishing, R linear, V convex and T threshold. Routes 1100 and 0011 swap the newest or oldest two visible posts across groups. Each must pass separately. Local route 0000 contributes to the simultaneous correction alone.

[Absolute window rates](../c3n/cells.csv) · [All paired intervals and numerical predictions](../c3n/intervals.csv) · [Joint first targets](../c3n/first-targets.csv) · [Decision rules](c3n-design.md#decisions)

<!-- C3n results -->

### All 65 preregistered predictions

**30 reproduced, 27 refuted, 8 stated.** Each row assigns consecutive IDs from left to right. A stated claim remains unresolved. Test decisions use unrounded intervals.

| IDs | Field | Test | U | W | R | V | T |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L417–421 | EA | ≥1 | refuted | refuted | refuted | reproduced | refuted |
| L422–426 | EO | ≥1 | refuted | refuted | refuted | reproduced | refuted |
| L427–431 | ED | within ±1 | reproduced | reproduced | reproduced | refuted | reproduced |
| L432–436 | LA | ≥1 | refuted | refuted | refuted | reproduced | refuted |
| L437–441 | LO | ≥1 | refuted | refuted | refuted | reproduced | refuted |
| L442–446 | LD | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L447–451 | XA | ≥1 | refuted | refuted | refuted | refuted | refuted |
| L452–456 | XO | ≥1 | refuted | refuted | refuted | refuted | refuted |
| L457–461 | XD | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L462–466 | XA | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L467–471 | XO | within ±1 | reproduced | reproduced | reproduced | reproduced | reproduced |
| L472–476 | AA | >0 | stated | stated | stated | reproduced | stated |
| L477–481 | OO | >0 | stated | stated | stated | reproduced | stated |

### Joint requirements

| Question | U | W | R | V | T |
| --- | --- | --- | --- | --- | --- |
| Displacement | refuted | refuted | refuted | reproduced | refuted |
| Persistence with similar division | refuted | refuted | refuted | reproduced | refuted |
| Extended persistence | refuted | refuted | refuted | refuted | refuted |
| Convergence at X | reproduced | reproduced | reproduced | reproduced | reproduced |
| Recurrence | stated | stated | stated | reproduced | stated |

### Convex response V on the two connected routes

Percentage points with simultaneous 95% intervals. A positive O or OO means less agreement for the original after four assignments. A positive A or AA means more for the alternative. D is the change in division.

| Field | 1100 voter A | 1100 voter B | 0011 voter A | 0011 voter B |
| --- | ---: | ---: | ---: | ---: |
| EA | +5.093 [+4.919, +5.268] | +4.552 [+4.386, +4.719] | +4.755 [+4.585, +4.924] | +4.522 [+4.356, +4.688] |
| EO | +3.497 [+3.357, +3.636] | +3.416 [+3.279, +3.554] | +3.052 [+2.921, +3.182] | +3.152 [+3.018, +3.286] |
| ED | −1.597 [−1.801, −1.393] | −1.136 [−1.333, −0.939] | −1.703 [−1.901, −1.506] | −1.370 [−1.566, −1.174] |
| LA | +1.624 [+1.510, +1.738] | +1.577 [+1.464, +1.689] | +1.515 [+1.403, +1.627] | +1.452 [+1.342, +1.562] |
| LO | +1.629 [+1.514, +1.745] | +1.585 [+1.470, +1.699] | +1.509 [+1.397, +1.621] | +1.443 [+1.333, +1.553] |
| LD | +0.005 [−0.122, +0.133] | +0.008 [−0.118, +0.134] | −0.006 [−0.132, +0.120] | −0.009 [−0.133, +0.116] |
| XA | +0.156 [+0.106, +0.205] | +0.148 [+0.099, +0.197] | +0.122 [+0.076, +0.168] | +0.113 [+0.067, +0.158] |
| XO | +0.143 [+0.095, +0.192] | +0.154 [+0.104, +0.203] | +0.124 [+0.078, +0.170] | +0.118 [+0.072, +0.164] |
| XD | −0.012 [−0.065, +0.040] | +0.006 [−0.047, +0.058] | +0.002 [−0.048, +0.052] | +0.005 [−0.044, +0.055] |
| AA | +2.527 [+2.368, +2.686] | +2.338 [+2.184, +2.492] | +2.236 [+2.086, +2.387] | +2.114 [+1.968, +2.261] |
| OO | +2.065 [+1.920, +2.211] | +2.054 [+1.909, +2.199] | +1.740 [+1.605, +1.875] | +1.765 [+1.629, +1.901] |

### Absolute levels under V

Percentages of world-ticks for each window, then percentages of worlds for recurrence. AA and OO require the same first target in E and L.

| Route | Arm | EA | EO | ED | LA | LO | LD | XA | XO | XD | AA | OO |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1100 | PAR | 6.237 | 0.957 | 92.807 | 7.878 | 6.445 | 85.677 | 7.334 | 7.156 | 85.510 | 3.245 | 0.694 |
| 1100 | LAR | 1.143 | 4.453 | 94.403 | 6.254 | 8.075 | 85.672 | 7.178 | 7.299 | 85.523 | 0.718 | 2.760 |
| 1100 | PBR | 5.616 | 0.997 | 93.387 | 7.797 | 6.538 | 85.665 | 7.320 | 7.156 | 85.524 | 3.013 | 0.748 |
| 1100 | LBR | 1.064 | 4.414 | 94.523 | 6.220 | 8.123 | 85.657 | 7.172 | 7.310 | 85.518 | 0.675 | 2.802 |
| 0011 | PAR | 5.890 | 0.893 | 93.217 | 7.411 | 6.133 | 86.456 | 6.968 | 6.840 | 86.192 | 2.901 | 0.653 |
| 0011 | LAR | 1.135 | 3.945 | 94.920 | 5.896 | 7.642 | 86.462 | 6.847 | 6.964 | 86.190 | 0.665 | 2.393 |
| 0011 | PBR | 5.628 | 0.984 | 93.388 | 7.349 | 6.197 | 86.454 | 6.953 | 6.851 | 86.196 | 2.762 | 0.697 |
| 0011 | LBR | 1.106 | 4.136 | 94.758 | 5.897 | 7.640 | 86.463 | 6.841 | 6.968 | 86.191 | 0.647 | 2.462 |

<!-- End C3n results -->

## Verification and limits

We drew 262,144 independent paired worlds in each comparison. Arms, routes, rules and outcomes share inputs as registered. The 60 cells contain 15,728,640 histories and 7,549,747,200 post-zero ballot slots including overrides. The paired world remains the unit of analysis. We used [simultaneous empirical Bernstein intervals](c3n-design.md#sampling-and-uncertainty) on the 330 distinct contrasts, including the local route. Tests of a minimum and of equivalence on the same X contrast use the same interval. Verdict counts summarize dependent tests.

The [independent reconstruction](../c3n/audit.py) builds a graph of voter identities, decodes schedules, samples with scalar cutoffs and reconstructs every roster. It matched the signed ballot hashes, per-world counts, first labels, tick curves, joint tables, intervals and decisions. The [probability calculation](../c3n/benchmark.py) integrates schedules and propagates probability over five retained pairs. It tracks first targets without counting later hits twice. It recovered C3m's numerical division rates for the two matching windows within 10⁻¹¹. **All 330 numerical contrasts fell inside their simulation intervals.** Across the 540 joint probabilities the largest absolute gap from simulation was under 0.07 percentage points. The numerical model shares the transition law.

This tests an intervention history in a fixed two-target model. A reversal names the alternative even if the voter would have chosen it freely. Individual memory, motives, retaliation, expulsion and choice among additional targets are absent. Similar division can coexist with frequent disagreement. No conclusion about human behavior or Girard follows. G4 and #66 remain open.

## Reproduction

[Registered design and claims](https://github.com/weklund/mimetic-lab/commit/4dcf0e1dfa631e88fc7cfd46356c33ef0c8a2449) · [Implementation before full trials](https://github.com/weklund/mimetic-lab/commit/1cae58488b721a1105867709f3bbda386c4d0eee) · [Evidence archive](https://github.com/weklund/mimetic-lab/commit/d493d14928c2d051ef7074ce40269ecb8a2f4982)

Use Python 3.12 and the [pinned dependencies](../e2/requirements.txt) from the repository root.

```bash
python -m unittest eval.c3n.test_c3n -v
for rule in U W R V T
do
  python -m eval.c3n --replay --rule "$rule"
  python -m eval.c3n.audit --rule "$rule"
  python -m eval.c3n.benchmark --rule "$rule" --check
done
python -m eval.c3n.report --check
```

Each [family archive](../c3n/) stores JSON totals and SHA-256 hashes of the actual signed ballot bytes in world order from tick zero through 240, CSV counts of the three roster states per tick, compressed per-world observations and numerical predictions. Decompress the binary as unsigned bytes. Read 262,144 rows of four intermediate dates in voter order. Then read routes 0000, 1100 and 0011 with arms PAR, LAR, PBR, LBR per route. Each cell contains 262,144 rows of eleven bytes. The first nine are tick counts EA, EO, ED, LA, LO, LD, XA, XO, XD. The last two label the first target in E and L, with 0 for alternative, 1 for original and 2 for neither. Replay compares the decompressed bytes. To regenerate, use `--write` in place of `--replay` and omit `--check` from the numerical and report commands.

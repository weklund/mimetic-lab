# Milestone 1 boundary alternatives: labeled run v0

Status: labeled extension. Not an official C-T2b ensemble and not an official verdict.
Pre-registration: `eval/alternatives/design-v0.md` (untouched) and Lab scoring picks in PR #26 review 5878271329.

This report records the first run of the six pre-registered alternative ensembles. Official traces were not written. Black's pinned code at `89e7bbb` was not modified and was not run.

## Command, versions, and hashes

Exact commands, from the repository root:

```
python3 eval/alternatives/run_alternatives.py --workers 4
python3 eval/alternatives/score_alternatives.py
```

- Git SHA of the runner commit: `8c68d7a78133cdf12ca81a254537f9f56d57a3ad`
- `run_alternatives.py` SHA-256: `ba5134b1b2c3c2852fbfeff68eae30f55fa642b7dbf7845a349e99ae8c22e4e0`
- `score_alternatives.py` SHA-256: `1947bd9944862c8d602388533dd995f56154e3edee55cb268082c7a5d1d4df39`
- Runtime: 255.310 seconds
- Python 3.12.3, NumPy 1.26.4, NetworkX 3.7

Graph: `networkx.watts_strogatz_graph(N, k, 0.15, seed=trial_seed)`, the same call shape as Black's pinned `GirardSimulation`. Dynamics RNG: `numpy.random.default_rng(trial_seed)`. Initialization draws a uniform living non-self target for each agent. Each step draws mix flags for all agents, then categorical targets, both from the start-of-step target vector, and applies the draws together.

Outputs use schema `mimetic-lab.alternative-summary.v0`, `is_official: false`, an `alternative_id`, and a `formalization_delta`. `contract_version` is null.

## Protocol

Watts-Strogatz, rewire 0.15, N in {50, 100, 200}, k = 6, 12, 20. Seeds `42 + r * 1000` for r = 0..19. Horizon 800. No expulsion. Alpha 0.15. Synchronous start-of-step updates. D1: every living agent eligible, reported target `T_i`, agreement `max_j count(T == j) / N`. D2: `t95` is the first 0-based t such that agreement[t+m] >= 0.95 for all m in 0..9. D4: peak modal = max(agreement); final modal = mean of the last 50 agreement values; peak gini is N/A on every cell because these alternatives have no received-aggression vector. Sd is NumPy `std` (ddof 0) across 20 seeds.

## Verdicts

Primary uniqueness bar (a), neighbor-restricted Alternative 1 on the wide sweep (`alt-herding-wide-v0`): **NON_MONOTONE**. This is not a PASS.

Primary location bar (b) and strict match, neighbor-restricted Alternative 1 on the published grid (`alt-herding-v0`): **FAIL** and **FAIL**.

Global-count sensitivity is labeled sensitivity, not primary. Its wide-sweep bar (a) is **PASS**. That does not convert the primary neighbor rule into a pass. Design-v0: if only the global variant matches, say so; do not treat it as a pass of the primary.

| Ensemble | Role | Bar (a) | Bar (b) | Strict |
|---|---|---|---|---|
| `alt-herding-v0` | Alternative 1 primary, published grid | not scored on this grid | FAIL | FAIL |
| `alt-herding-wide-v0` | Alternative 1 primary, wide sweep | NON_MONOTONE | not scored | not scored |
| `alt-herding-global-v0` | Alternative 1 global sensitivity, published grid | not scored on this grid | FAIL | FAIL |
| `alt-herding-global-wide-v0` | Alternative 1 global sensitivity, wide sweep | PASS | not scored | not scored |
| `alt-random-v0` | Alternative 2 negative control | N/A (no gamma, no wide sweep) | FAIL | FAIL |
| `alt-linear-herding-v0` | Alternative 3, gamma = 1.00 slice | not scored | not scored | not scored |

A bar (a) PASS on the global sensitivity bears only on whether Black's AC package is uniquely supported as a generator of a Table 2b-style phase-boundary output, and only for that sensitivity rule. It is not a disproof of Girard, not a status change on G4 or B1, and not a judgment that Girard's theory is true or false. The primary neighbor rule did not pass bar (a).

## What the numbers show

Neighbor-restricted Alternative 1 is 0/20 at gamma 0.25, 0.50, and 0.75 at every N. Convergence then rises and later falls. At N = 50 the rate is 19/20 at 1.30 and 18/20 at 1.40. At N = 100 the rate is 20/20 from 1.20 through 2.00 and 10/20 at 3.00. At N = 200 the rate is 20/20 from 1.20 through 1.50 and 13/20 at 3.00. The pre-registered monotonicity check therefore returns NON_MONOTONE at each N. Bar (a) is not scored as PASS. The low end of this sweep is 0%, so the inconclusive clause does not apply.

On the published five-point grid the same neighbor rule is already well above 0% at gamma 1.01 (10/20, 7/20, 2/20) and does not reach 20/20 at 1.04 or 1.05. N = 50 is also non-monotone on that grid (10, 10, 9, 11, 13). Bar (b) and the strict count match both fail. That fail says the neighbor rule does not reproduce the boundary at the published gamma values. It is not a uniqueness verdict by itself.

The global-count sensitivity is 0/20 at 0.25, 0.50, and 0.75 at every N, then 12/20, 13/20, and 2/20 at 1.00, then 20/20 from 1.10 through 3.00. Width is 1 at each N, so sharpening holds. Bar (a) on that sensitivity is PASS. The published-grid location bar still fails: rates at 1.01 are 12/20, 15/20, and 6/20. The coarse wide-sweep spacing means a width of 1 should not be over-read.

Random targeting converged on 0/20 trials at every N and every published gamma. Peak modal stayed near 0.137, 0.075, and 0.039. Bar (b) and strict fail, as expected. This control is weak: a fail does not show that the criteria can fail a non-flat rule.

Linear herding is the gamma = 1.00 slice of `alt-herding-wide-v0`, not a second independent test. D2 rates are 12/20, 6/20, and 0/20 at N = 50, 100, 200. Mean peak modal is 0.944, 0.925, and 0.773, against B2's published Table 2 peak modal of 0.240. Under self-exclusion the (N-1)/N near-consensus state is metastable, not absorbing, so a D2 pass at 800 steps is a run-length result under noise that mostly measures the horizon, and does not show B2 fails as a general fact about linear transmission.

Secondary median t95 at gamma 1.05, compared under rule A with published 88, 98, 102, misses at every N for the primary neighbor rule (442 among 13 converged, 572 among 15, 502 among 17). The global sensitivity also misses (358.5 among 16, 297 among 19, 399 among 18). Random targeting has no converged trials. This check is secondary and carries little weight because Alternative 1's gamma is count-convexity, not hostility salience.

## Convergence rates

Counts are converged trials out of 20.

### alt-herding-v0 (primary, published grid)

| N | 1.01 | 1.02 | 1.03 | 1.04 | 1.05 |
|---|---|---|---|---|---|
| 50 | 10/20 | 10/20 | 9/20 | 11/20 | 13/20 |
| 100 | 7/20 | 11/20 | 11/20 | 14/20 | 15/20 |
| 200 | 2/20 | 6/20 | 8/20 | 15/20 | 17/20 |

Published Table 2b counts: N=50 `[0, 2, 18, 20, 20]`, N=100 and N=200 `[0, 0, 20, 20, 20]`.

### alt-herding-wide-v0 (primary, wide sweep)

| N | 0.25 | 0.50 | 0.75 | 1.00 | 1.10 | 1.20 | 1.30 | 1.40 | 1.50 | 1.75 | 2.00 | 2.25 | 2.50 | 2.75 | 3.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 50 | 0 | 0 | 0 | 12 | 15 | 18 | 19 | 18 | 18 | 20 | 20 | 18 | 16 | 19 | 18 |
| 100 | 0 | 0 | 0 | 6 | 18 | 20 | 20 | 20 | 20 | 20 | 20 | 19 | 18 | 15 | 10 |
| 200 | 0 | 0 | 0 | 0 | 19 | 20 | 20 | 20 | 20 | 19 | 19 | 19 | 17 | 16 | 13 |

Each cell is out of 20.

### alt-herding-global-v0 (sensitivity, published grid)

| N | 1.01 | 1.02 | 1.03 | 1.04 | 1.05 |
|---|---|---|---|---|---|
| 50 | 12/20 | 15/20 | 15/20 | 15/20 | 16/20 |
| 100 | 15/20 | 16/20 | 15/20 | 17/20 | 19/20 |
| 200 | 6/20 | 9/20 | 14/20 | 15/20 | 18/20 |

### alt-herding-global-wide-v0 (sensitivity, wide sweep)

| N | 0.25 | 0.50 | 0.75 | 1.00 | 1.10 | 1.20 | 1.30 | 1.40 | 1.50 | 1.75 | 2.00 | 2.25 | 2.50 | 2.75 | 3.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 50 | 0 | 0 | 0 | 12 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 |
| 100 | 0 | 0 | 0 | 13 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 |
| 200 | 0 | 0 | 0 | 2 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 |

Each cell is out of 20.

### alt-random-v0 (negative control)

Every published-grid cell is 0/20 at N = 50, 100, and 200. Gamma is unused; the five columns repeat the same runs.

### alt-linear-herding-v0 (gamma = 1.00 slice)

| N | converged | peak modal mean | B2 published peak modal |
|---|---|---|---|
| 50 | 12/20 | 0.9440 | 0.240 |
| 100 | 6/20 | 0.9245 | 0.240 |
| 200 | 0/20 | 0.7730 | 0.240 |

## D4 summaries

Peak gini is N/A on every cell. Median t95 is over converged trials only.

### alt-herding-v0

| N | gamma | conv | peak mean | peak sd | final mean | final sd | median t95 |
|---|---|---|---|---|---|---|---|
| 50 | 1.01 | 10/20 | 0.9440 | 0.0528 | 0.7111 | 0.1379 | 512.0 |
| 50 | 1.02 | 10/20 | 0.9550 | 0.0357 | 0.7140 | 0.1345 | 496.0 |
| 50 | 1.03 | 9/20 | 0.9560 | 0.0350 | 0.7305 | 0.1466 | 449.0 |
| 50 | 1.04 | 11/20 | 0.9580 | 0.0357 | 0.7316 | 0.1455 | 442.0 |
| 50 | 1.05 | 13/20 | 0.9590 | 0.0377 | 0.7495 | 0.1432 | 442.0 |
| 100 | 1.01 | 7/20 | 0.9265 | 0.0646 | 0.7282 | 0.1333 | 572.0 |
| 100 | 1.02 | 11/20 | 0.9365 | 0.0646 | 0.7485 | 0.1497 | 503.0 |
| 100 | 1.03 | 11/20 | 0.9420 | 0.0566 | 0.7647 | 0.1370 | 467.0 |
| 100 | 1.04 | 14/20 | 0.9535 | 0.0574 | 0.7901 | 0.1510 | 520.0 |
| 100 | 1.05 | 15/20 | 0.9580 | 0.0543 | 0.8154 | 0.1371 | 572.0 |
| 200 | 1.01 | 2/20 | 0.7987 | 0.1148 | 0.6514 | 0.1417 | 567.0 |
| 200 | 1.02 | 6/20 | 0.8685 | 0.1144 | 0.7665 | 0.1503 | 636.5 |
| 200 | 1.03 | 8/20 | 0.9175 | 0.0836 | 0.8483 | 0.1243 | 588.0 |
| 200 | 1.04 | 15/20 | 0.9530 | 0.0799 | 0.9079 | 0.1240 | 639.0 |
| 200 | 1.05 | 17/20 | 0.9653 | 0.0811 | 0.9174 | 0.1322 | 502.0 |

### alt-herding-wide-v0

| N | gamma | conv | peak mean | peak sd | final mean | final sd | median t95 |
|---|---|---|---|---|---|---|---|
| 50 | 0.25 | 0/20 | 0.6730 | 0.0736 | 0.4561 | 0.0750 | -- |
| 50 | 0.50 | 0/20 | 0.7530 | 0.0545 | 0.4953 | 0.0723 | -- |
| 50 | 0.75 | 0/20 | 0.8600 | 0.0580 | 0.5853 | 0.1118 | -- |
| 50 | 1.00 | 12/20 | 0.9440 | 0.0615 | 0.7417 | 0.1506 | 520.0 |
| 50 | 1.10 | 15/20 | 0.9640 | 0.0344 | 0.7833 | 0.1180 | 435.0 |
| 50 | 1.20 | 18/20 | 0.9750 | 0.0218 | 0.8369 | 0.1098 | 453.0 |
| 50 | 1.30 | 19/20 | 0.9800 | 0.0000 | 0.8528 | 0.1310 | 423.0 |
| 50 | 1.40 | 18/20 | 0.9770 | 0.0095 | 0.8774 | 0.1085 | 350.0 |
| 50 | 1.50 | 18/20 | 0.9760 | 0.0136 | 0.9068 | 0.0830 | 270.5 |
| 50 | 1.75 | 20/20 | 0.9800 | 0.0000 | 0.9413 | 0.0685 | 270.0 |
| 50 | 2.00 | 20/20 | 0.9800 | 0.0000 | 0.9637 | 0.0280 | 167.5 |
| 50 | 2.25 | 18/20 | 0.9590 | 0.0668 | 0.9376 | 0.1047 | 261.0 |
| 50 | 2.50 | 16/20 | 0.9500 | 0.0618 | 0.9240 | 0.1108 | 176.5 |
| 50 | 2.75 | 19/20 | 0.9720 | 0.0349 | 0.9553 | 0.0806 | 282.0 |
| 50 | 3.00 | 18/20 | 0.9570 | 0.0691 | 0.9452 | 0.0965 | 341.5 |
| 100 | 0.25 | 0/20 | 0.3775 | 0.0197 | 0.2684 | 0.0193 | -- |
| 100 | 0.50 | 0/20 | 0.4440 | 0.0445 | 0.3173 | 0.0431 | -- |
| 100 | 0.75 | 0/20 | 0.5945 | 0.0623 | 0.4119 | 0.0793 | -- |
| 100 | 1.00 | 6/20 | 0.9245 | 0.0528 | 0.7355 | 0.1272 | 513.0 |
| 100 | 1.10 | 18/20 | 0.9830 | 0.0219 | 0.8905 | 0.1183 | 420.5 |
| 100 | 1.20 | 20/20 | 0.9895 | 0.0022 | 0.9329 | 0.0843 | 260.5 |
| 100 | 1.30 | 20/20 | 0.9900 | 0.0000 | 0.9764 | 0.0090 | 248.0 |
| 100 | 1.40 | 20/20 | 0.9900 | 0.0000 | 0.9802 | 0.0094 | 204.0 |
| 100 | 1.50 | 20/20 | 0.9900 | 0.0000 | 0.9855 | 0.0055 | 199.0 |
| 100 | 1.75 | 20/20 | 0.9900 | 0.0000 | 0.9880 | 0.0024 | 312.5 |
| 100 | 2.00 | 20/20 | 0.9900 | 0.0000 | 0.9887 | 0.0022 | 330.0 |
| 100 | 2.25 | 19/20 | 0.9880 | 0.0087 | 0.9847 | 0.0208 | 327.0 |
| 100 | 2.50 | 18/20 | 0.9670 | 0.0716 | 0.9575 | 0.0943 | 424.0 |
| 100 | 2.75 | 15/20 | 0.9245 | 0.1183 | 0.9085 | 0.1469 | 428.0 |
| 100 | 3.00 | 10/20 | 0.8415 | 0.1557 | 0.8187 | 0.1785 | 476.5 |
| 200 | 0.25 | 0/20 | 0.2095 | 0.0131 | 0.1497 | 0.0076 | -- |
| 200 | 0.50 | 0/20 | 0.2568 | 0.0147 | 0.1816 | 0.0177 | -- |
| 200 | 0.75 | 0/20 | 0.3573 | 0.0367 | 0.2385 | 0.0271 | -- |
| 200 | 1.00 | 0/20 | 0.7730 | 0.0886 | 0.6186 | 0.0903 | -- |
| 200 | 1.10 | 19/20 | 0.9860 | 0.0392 | 0.9583 | 0.0534 | 415.0 |
| 200 | 1.20 | 20/20 | 0.9950 | 0.0000 | 0.9890 | 0.0048 | 264.0 |
| 200 | 1.30 | 20/20 | 0.9950 | 0.0000 | 0.9894 | 0.0058 | 202.0 |
| 200 | 1.40 | 20/20 | 0.9950 | 0.0000 | 0.9906 | 0.0057 | 208.5 |
| 200 | 1.50 | 20/20 | 0.9950 | 0.0000 | 0.9925 | 0.0030 | 212.0 |
| 200 | 1.75 | 19/20 | 0.9873 | 0.0338 | 0.9818 | 0.0510 | 395.0 |
| 200 | 2.00 | 19/20 | 0.9758 | 0.0839 | 0.9740 | 0.0898 | 429.0 |
| 200 | 2.25 | 19/20 | 0.9718 | 0.1013 | 0.9697 | 0.1083 | 552.0 |
| 200 | 2.50 | 17/20 | 0.9345 | 0.1573 | 0.9249 | 0.1748 | 618.0 |
| 200 | 2.75 | 16/20 | 0.9030 | 0.1887 | 0.8917 | 0.2126 | 499.5 |
| 200 | 3.00 | 13/20 | 0.9010 | 0.1483 | 0.8812 | 0.1633 | 630.0 |

### alt-herding-global-v0

| N | gamma | conv | peak mean | peak sd | final mean | final sd | median t95 |
|---|---|---|---|---|---|---|---|
| 50 | 1.01 | 12/20 | 0.9740 | 0.0111 | 0.7799 | 0.1203 | 458.0 |
| 50 | 1.02 | 15/20 | 0.9740 | 0.0111 | 0.7854 | 0.1291 | 401.0 |
| 50 | 1.03 | 15/20 | 0.9760 | 0.0080 | 0.7687 | 0.1279 | 375.0 |
| 50 | 1.04 | 15/20 | 0.9770 | 0.0071 | 0.8259 | 0.1247 | 417.0 |
| 50 | 1.05 | 16/20 | 0.9780 | 0.0060 | 0.8140 | 0.1113 | 358.5 |
| 100 | 1.01 | 15/20 | 0.9740 | 0.0285 | 0.7993 | 0.1450 | 500.0 |
| 100 | 1.02 | 16/20 | 0.9675 | 0.0487 | 0.8040 | 0.1307 | 413.0 |
| 100 | 1.03 | 15/20 | 0.9660 | 0.0479 | 0.8396 | 0.1336 | 394.0 |
| 100 | 1.04 | 17/20 | 0.9815 | 0.0252 | 0.8738 | 0.1217 | 366.0 |
| 100 | 1.05 | 19/20 | 0.9860 | 0.0174 | 0.9057 | 0.0960 | 297.0 |
| 200 | 1.01 | 6/20 | 0.8725 | 0.0962 | 0.7219 | 0.1459 | 532.0 |
| 200 | 1.02 | 9/20 | 0.9170 | 0.0824 | 0.7874 | 0.1410 | 523.0 |
| 200 | 1.03 | 14/20 | 0.9538 | 0.0680 | 0.8648 | 0.1442 | 492.5 |
| 200 | 1.04 | 15/20 | 0.9670 | 0.0515 | 0.8954 | 0.1288 | 456.0 |
| 200 | 1.05 | 18/20 | 0.9825 | 0.0361 | 0.9469 | 0.0712 | 399.0 |

### alt-herding-global-wide-v0

| N | gamma | conv | peak mean | peak sd | final mean | final sd | median t95 |
|---|---|---|---|---|---|---|---|
| 50 | 0.25 | 0/20 | 0.4130 | 0.0430 | 0.2807 | 0.0270 | -- |
| 50 | 0.50 | 0/20 | 0.5120 | 0.0462 | 0.3533 | 0.0534 | -- |
| 50 | 0.75 | 0/20 | 0.7530 | 0.0980 | 0.4975 | 0.1004 | -- |
| 50 | 1.00 | 12/20 | 0.9710 | 0.0195 | 0.7401 | 0.1255 | 494.5 |
| 50 | 1.10 | 20/20 | 0.9800 | 0.0000 | 0.9025 | 0.0867 | 225.0 |
| 50 | 1.20 | 20/20 | 0.9800 | 0.0000 | 0.9527 | 0.0254 | 104.5 |
| 50 | 1.30 | 20/20 | 0.9800 | 0.0000 | 0.9682 | 0.0111 | 88.5 |
| 50 | 1.40 | 20/20 | 0.9800 | 0.0000 | 0.9714 | 0.0111 | 74.0 |
| 50 | 1.50 | 20/20 | 0.9800 | 0.0000 | 0.9769 | 0.0027 | 49.0 |
| 50 | 1.75 | 20/20 | 0.9800 | 0.0000 | 0.9789 | 0.0018 | 39.5 |
| 50 | 2.00 | 20/20 | 0.9800 | 0.0000 | 0.9797 | 0.0014 | 30.0 |
| 50 | 2.25 | 20/20 | 0.9800 | 0.0000 | 0.9797 | 0.0014 | 25.5 |
| 50 | 2.50 | 20/20 | 0.9800 | 0.0000 | 0.9800 | 0.0000 | 23.0 |
| 50 | 2.75 | 20/20 | 0.9800 | 0.0000 | 0.9800 | 0.0000 | 21.0 |
| 50 | 3.00 | 20/20 | 0.9800 | 0.0000 | 0.9800 | 0.0000 | 21.0 |
| 100 | 0.25 | 0/20 | 0.2295 | 0.0180 | 0.1584 | 0.0097 | -- |
| 100 | 0.50 | 0/20 | 0.3005 | 0.0196 | 0.2031 | 0.0184 | -- |
| 100 | 0.75 | 0/20 | 0.4570 | 0.0628 | 0.3102 | 0.0661 | -- |
| 100 | 1.00 | 13/20 | 0.9495 | 0.0671 | 0.7509 | 0.1455 | 570.0 |
| 100 | 1.10 | 20/20 | 0.9900 | 0.0000 | 0.9630 | 0.0258 | 191.5 |
| 100 | 1.20 | 20/20 | 0.9900 | 0.0000 | 0.9829 | 0.0061 | 102.5 |
| 100 | 1.30 | 20/20 | 0.9900 | 0.0000 | 0.9868 | 0.0047 | 68.5 |
| 100 | 1.40 | 20/20 | 0.9900 | 0.0000 | 0.9872 | 0.0052 | 55.5 |
| 100 | 1.50 | 20/20 | 0.9900 | 0.0000 | 0.9887 | 0.0025 | 46.5 |
| 100 | 1.75 | 20/20 | 0.9900 | 0.0000 | 0.9897 | 0.0007 | 33.0 |
| 100 | 2.00 | 20/20 | 0.9900 | 0.0000 | 0.9900 | 0.0001 | 29.5 |
| 100 | 2.25 | 20/20 | 0.9900 | 0.0000 | 0.9900 | 0.0000 | 25.5 |
| 100 | 2.50 | 20/20 | 0.9900 | 0.0000 | 0.9900 | 0.0000 | 23.0 |
| 100 | 2.75 | 20/20 | 0.9900 | 0.0000 | 0.9900 | 0.0000 | 21.0 |
| 100 | 3.00 | 20/20 | 0.9900 | 0.0000 | 0.9900 | 0.0000 | 21.0 |
| 200 | 0.25 | 0/20 | 0.1210 | 0.0080 | 0.0851 | 0.0046 | -- |
| 200 | 0.50 | 0/20 | 0.1532 | 0.0100 | 0.1084 | 0.0053 | -- |
| 200 | 0.75 | 0/20 | 0.2442 | 0.0258 | 0.1677 | 0.0184 | -- |
| 200 | 1.00 | 2/20 | 0.7772 | 0.1309 | 0.5966 | 0.1290 | 531.5 |
| 200 | 1.10 | 20/20 | 0.9950 | 0.0000 | 0.9860 | 0.0064 | 200.5 |
| 200 | 1.20 | 20/20 | 0.9950 | 0.0000 | 0.9914 | 0.0039 | 118.0 |
| 200 | 1.30 | 20/20 | 0.9950 | 0.0000 | 0.9933 | 0.0025 | 71.5 |
| 200 | 1.40 | 20/20 | 0.9950 | 0.0000 | 0.9943 | 0.0009 | 53.5 |
| 200 | 1.50 | 20/20 | 0.9950 | 0.0000 | 0.9948 | 0.0004 | 44.0 |
| 200 | 1.75 | 20/20 | 0.9950 | 0.0000 | 0.9949 | 0.0002 | 32.5 |
| 200 | 2.00 | 20/20 | 0.9950 | 0.0000 | 0.9950 | 0.0000 | 26.0 |
| 200 | 2.25 | 20/20 | 0.9950 | 0.0000 | 0.9950 | 0.0000 | 24.0 |
| 200 | 2.50 | 20/20 | 0.9950 | 0.0000 | 0.9950 | 0.0000 | 22.0 |
| 200 | 2.75 | 20/20 | 0.9950 | 0.0000 | 0.9950 | 0.0000 | 22.0 |
| 200 | 3.00 | 20/20 | 0.9950 | 0.0000 | 0.9950 | 0.0000 | 22.0 |

### alt-random-v0

The five published gamma columns repeat the same runs.

| N | conv | peak mean | peak sd | final mean | final sd | median t95 |
|---|---|---|---|---|---|---|
| 50 | 0/20 | 0.1370 | 0.0114 | 0.0755 | 0.0039 | -- |
| 100 | 0/20 | 0.0745 | 0.0080 | 0.0428 | 0.0018 | -- |
| 200 | 0/20 | 0.0390 | 0.0037 | 0.0236 | 0.0011 | -- |

### alt-linear-herding-v0

| N | conv | peak mean | peak sd | final mean | final sd | median t95 |
|---|---|---|---|---|---|---|
| 50 | 12/20 | 0.9440 | 0.0615 | 0.7417 | 0.1506 | 520.0 |
| 100 | 6/20 | 0.9245 | 0.0528 | 0.7355 | 0.1272 | 513.0 |
| 200 | 0/20 | 0.7730 | 0.0886 | 0.6186 | 0.0903 | -- |

## Secondary median t95 at gamma 1.05

Rule A: a reproduced median matches a printed integer iff the absolute difference is at most 0.5, plus 1e-12.

| Ensemble | N=50 median (n conv) | vs 88 | N=100 median (n conv) | vs 98 | N=200 median (n conv) | vs 102 |
|---|---|---|---|---|---|---|
| alt-herding-v0 | 442.0 (13) | miss | 572.0 (15) | miss | 502.0 (17) | miss |
| alt-herding-global-v0 | 358.5 (16) | miss | 297.0 (19) | miss | 399.0 (18) | miss |
| alt-random-v0 | none (0) | miss | none (0) | miss | none (0) | miss |

## Girard fidelity and epistemic limits

Alternative 1 is not cleanly non-Girardian: it formalizes G4's snowball clause without the acquisitive stage. Whether a recruitment-only rule is still Girard's mechanism is not settled by Second Brain, and a match does not decide it.

Alternative 2 (random targeting) is a non-Girardian negative control. Alternative 3 (linear herding, gamma = 1) is in the O7 voter-model family; under self-exclusion the (N-1)/N near-consensus state is metastable, not absorbing, so a D2 pass at 800 steps is a run-length result under noise that mostly measures the horizon, and does not show B2 fails as a general fact about linear transmission.

Any bar (a) pass bears on whether Black's AC package is uniquely supported as a generator of a Table 2b-style phase-boundary output (the uniqueness reading of B1), not a disproof of Girard, not a status change on G4 or B1, and not a judgment that Girard's theory is true or false. The primary neighbor rule did not produce a bar (a) pass on this run. The global-count sensitivity did pass bar (a); that remains a sensitivity result, not a primary pass.

Official C-T2b sign-off still awaits Wes's two adoption comments on PR #42 and PR #46, so this PR is a labeled-extension comparison against the published Table 2b protocol, not an official verdict.

Mimetic Theory owns `claims/claims.yaml`. Issues #14, #15, and #16 remain open. This run does not edit the claim map.

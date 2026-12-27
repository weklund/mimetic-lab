# Replaying I3

[Preregistration](../models/i3-design.md) · [Results](../models/i3.md) · [Identification](https://github.com/weklund/mimetic-lab/issues/68) · [CI](../../.github/workflows/enumeration-tests.yml)

From the repository root with Python 3.12 and the [pinned dependencies](../e2/requirements.txt) run

```sh
python -m unittest eval.i3.test_i3 -v
python -m eval.i3 --check
python -m eval.i3.report --check
```

The middle command regenerates all seven evidence files in memory. Only `--write` replaces them. Compare decompressed CSV, allowing one last printed decimal for computed rates across math libraries. Decisions, worst settings, crossing points and audit counts must match exactly. The final command checks the figure and independently scans the 30 rule-level curves for their crossings. Omit its flag to regenerate the SVG.

## Reading the tables

Rates are fractions of one to ten decimals. Decisions use the population calculation before rounding. The fields percent and delivery are percentages. A trial contains independent worlds, each with at most one scored response. Route codes are strings, including the leading zeros in 0011. The original setting codes and assignments are defined in [I2](../i2/README.md).

- `strata.csv` records unconditional mass, match and mismatch mass given that a fair target is shown, and nonblank mass if the ordinary ballot is shown. All columns include the probability of the stratum. The first four rows per setting index the absolute sum of the older votes among nonopposing worlds. The fifth is the natural stratum.
- `allocation.csv.gz` stores offer probabilities in each nonopposing stratum at each grid point. A zero-mass stratum has no effect on cost.
- `grid.csv.gz` contains 40 settings × 3 policies × 2 delivery rates × 101 offer percentages. The offer column is the fraction of **all** worlds offered an artificial target. The expected count is 512 times that fraction. Eligible counts all randomized worlds. Informative counts the ones with a nonblank response. Agreement is conditional on information. Power and sham are unconditional rejection probabilities. A policy is uniform, close first or strong first.
- `natural.csv` gives the 1,024-world alternative. `crossings.csv` lists first and sustained 80% crossings. An empty cell means none. A row marked all requires the specified settings to succeed at the same percentage.
- `verdicts.csv` lists the least favorable comparison for each prediction. The advantage rows use the named subtraction order. Guard rows subtract natural power. Both are differences in fractions of one. All other rows use power.
- `audit.json` stores counts and the largest absolute simulation gap. A worlds entry gives offers, actual matches, actual misses, sham matches and sham misses out of 32,768. A trials entry counts actual and sham rejections out of 16,384 each. A natural1024 entry counts rejections in 16,384 doubled trials.

## Calculations and streams

The [model](model.py) groups histories by opposition, signed older sum and ordinary routed ballot. It integrates over both fair signs and the final private signal. The [power calculation](power.py) adds one Bernoulli trial at a time to update the upper tail using the probability mass at the moving cutoff. The [study](study.py) checks against I2's independent convolution at all registered checkpoints and the I2 archive at shared endpoints.

For the [audit](audit.py), NumPy PCG64 receives SeedSequence entropy [97379, stage, rule, route, arm, …]. Indices are zero based in UWRVT, (1100, 0011) and (PAR, PBR, LAR, LBR). Stage 0 supplies fresh histories from I2's forward simulator. Stage 1 appends the index in (uniform, close, strong), the delivery percentage and the offer percentage. The actual and sham votes share history, offer, score and delivery. Only the actual response uses the scored target on delivery. Stage 2 appends the same suffix and a sham indicator (0 or 1) to sample trial counts from the three integrated categories. Stage 3 samples doubled natural trials without a suffix. The audit checks the implementation with shared model assumptions. It does not decide any claim.

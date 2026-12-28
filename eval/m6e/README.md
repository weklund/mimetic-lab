# Replaying M6e

[Research report](../models/m6e.md) · [Synthetic design and thresholds](../models/m6e-design.md) · [24 decisions](verdicts.csv) · [Claim map](../../claims/claims.yaml)

Run from the repository root with Python 3.12. No network or external data are needed after installing the pinned dependencies. The standard checks leave the archive untouched.

```sh
python -m pip install -r eval/e2/requirements.txt
python -m unittest eval.m6e.test_m6e -v
python -m eval.m6e --check
python -m eval.m6e.audit
python -m eval.m6e.observed --check
python -m eval.m6e.report --check
```

## Publication order

1. [Design and L854 through L877](https://github.com/weklund/mimetic-lab/commit/ff29aab3a2d826eb5f3d99f64cbfd257efab32bc) before implementation.
2. [Simulation, estimators and decisions](https://github.com/weklund/mimetic-lab/commit/f8423925ff298fe15b504534105334c5038bde81) before registered draws.
3. [Calibration and forecasts](https://github.com/weklund/mimetic-lab/commit/52156a64b5470e93bd9bbf9249f6820b278e810d) before evaluation.
4. [Original run](https://github.com/weklund/mimetic-lab/commit/d601b699c19613ffef9f874390a5a177b4c3a02a) with the erroneous R forecast in cell 6.
5. [Repair correction](https://github.com/weklund/mimetic-lab/commit/0365229304dec2615536ac4017db10a98593005d) after evaluation. Only the activation for R in the repaired sixth panel changed. [Four decision components and three verdicts changed](../models/m6e.md#what-changed-after-evaluation). The initial results remain available as [as-run-forecasts.csv](as-run-forecasts.csv) and [as-run-verdicts.csv](as-run-verdicts.csv). For the entire first run use `python -m eval.m6e --check` at commit `d601b69` in a separate checkout.

The current replay regenerates the corrected files byte for byte. The report verifies SHA-256 digests of both original tables, the unchanged raw controls and the draw records from the first run, including all 36 holdout digests. The activation test reads the registration independently of the code. It also checks the support of every listed generator.

## Data and calculations

* [forecast.py](forecast.py) uses only stage 0. [control-counts.bin](control-counts.bin) contains little-endian unsigned 16-bit integers in C order. Decode with `np.fromfile(path, dtype="<u2").reshape(2, 3, 4096, 8, 3)`. The axes are clean then shared error, n = 800 / 3,200 / 12,800, trial, probe in F L I J V K R M order, and A total / B total / both. Each count refers to one probe group of n people in the synthetic law. An active cell's paired estimate is both/n and its independence estimate is A×B/n². Inactive estimates are zero. [forecasts.csv](forecasts.csv) gives the masks and means for every cell. No booking outcome enters the forecast.
* [tasks.py](tasks.py) draws final judgments or actions from the 252 [arm distributions](cells.csv). [exact.py](exact.py) calculates the [recording](recording.csv), [loss](loss.csv) and [audience](audience.csv) tables in exact probability units. [first-power.csv](first-power.csv) and [audience-power.csv](audience-power.csv) report fractions of all trials and Monte Carlo standard errors. All n values are per arm. No individual judgment history is observed.
* [holdout.py](holdout.py) separately generates unseen target sanctions. [population.csv](population.csv) gives all 12 profiles, exact sets and the first tolerance for each candidate, in percentage points. Blank sets mean no compatible rule. First rival is defined only for listed generators. [compatibility.csv](compatibility.csv) gives 360 analyses. Empty, multiple, correct and wrong partition trials. True multiple and candidate inclusions overlap these categories. A unique answer for an omitted generator is always wrong.
* [errors.csv](errors.csv) reports proportions. Accuracy compares the generating candidate against the true profile on listed worlds. Mean maximum error compares predictions with observed differences, minimizing across the eight candidates on omitted worlds only. Neither score selects a rule. Product forecasts are diagnostics. The marginal interval calculation permits all dependence.
* [observed.py](observed.py) adds an exploratory comparison after review. [observed-accuracy.csv](observed-accuracy.csv) covers the eight listed rules at all three budgets with clean paired controls and complete outcomes. Each trial scores the generating rule against all seven observed shown-minus-hidden differences, including inactive cells. The largest absolute error must be at most two percentage points. The file gives hit counts, rates, Monte Carlo standard errors and the number of hits where several candidates also fit. Replay verifies the published draw digests, error sums and counts of ambiguous trials. Use `python -m eval.m6e.observed --write` to regenerate only this supplement. It has no role in the registered decisions.
* [counts.jsonl](counts.jsonl) holds 78 series, seeded and ordered by stage, rule and budget. The Q1 and Q2 totals are target / other / remaining per arm. Q3 totals are full / retained target counts. Its SHA-256 digests cover little-endian uint16 trial counts of shape (4096, 14, 2). Its continuous error sums have denominator 4096 × n². The same holdout outcomes are used under all regimes. [study.py](study.py) scores the ledger using unrounded counts. Claim verdicts aggregate component statuses.
* [audit.py](audit.py) imports none of the simulation modules. It reconstructs the calibration bins, final laws, all draw streams, the tests on probability scales and the compatibility intervals one candidate at a time. The first audit attempt used blocks of 16 and diverged at the first boundary. Keep the registered 32-trial calls for bounded uint16 draws. Splitting the calls can change which random values are consumed. The independent calculations check implementation under the same probability laws and random streams.
* [report.py](report.py) checks the data, statements, statuses and tables without resampling. For intentional regeneration in a scratch checkout, use `python -m eval.m6e --calibrate` for controls, `python -m eval.m6e --write` for the evaluation and `python -m eval.m6e.report --write` for tables and the chart. The evaluation verifies both calibration files before reading the published counts.

The only evidence here concerns the specified synthetic response laws. L774 and the proposed human study are outside the decision set.

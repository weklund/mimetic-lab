# M6b · Replaying the synthetic audience experiments

[Report](../models/m6b.md) · [Locked design](../models/m6b-design.md) · [Verdicts](verdicts.csv) · [Milestone 43](https://github.com/weklund/mimetic-lab/milestone/43)

Run from the repository root with Python 3.12 in an isolated environment. The synthetic pipeline takes no participant records, credentials or external services.

```sh
python -m pip install -r eval/e2/requirements.txt
python -m unittest eval.m6b.test_m6b -v
python -m eval.m6b --check
python -m eval.m6b.report --check
```

The first replay runs the registered gates and 113 series with four workers. It compares seven archived files byte for byte. The second checks the ledger, claim statuses, rate tables, selected counts by independent calculation and generated sections of the report and figure. Use `--write` instead of `--check` only to regenerate the corresponding outputs. A refuted prediction passes CI when the recorded result reproduces. Changes to the claim map alone trigger the [lightweight check](../../.github/workflows/audience-claims.yml). The full replay runs on Ubuntu and macOS.

## Reading the archive

* [counts.jsonl](counts.jsonl) has one row per analysis, including the seed tuple, stream index and integer events. A seed identifies an experiment series. Do not sum denominators over rows that share it. The 155 loss rows reuse five series. The 24 naming rows use one each. The 112 recovery rows use 84 series because the Singles observations are scored twice.
* [loss.csv](loss.csv) gives the bounded and available-case results. Divide `half_points` by two for the expected percentage missing in each arm. The minimum and maximum are analytic population bounds. The crossing is the zero of the population lower endpoint as loss increases under the indicated pattern. It can fall outside the simulated range. The complete row uses the independent-loss slope. [limits.csv](limits.csv) retains the fractions. The raw totals of observed target answers and missing judgments use PH, PS, VH, VS order.
* [choice.csv](choice.csv) records the diagnostic intervals and joint events as rates. T measures target naming, A measures any naming, S measures target minus alternative and q measures the target share among those naming someone. Positive, negative and coverage refer to each primary interval. Equivalence requires the corresponding 90% interval within ±5 points. The suffix `only` requires a positive change on one margin and equivalence on the other. Raw outcomes are target, alternative, explicit abstention by arm.
* [recovery.csv](recovery.csv) records posterior calls and abstentions. Strength is the gain in points. Size is the number of fitted models. A blank R column means R was unavailable. Calls about an omitted generator count as wrong. Raw probe totals use the order in [motives.py](motives.py), with target, alternative and explicit abstention within each probe. The classifier's abstention concerns a statistical decision and is separate from an observer declining to name a suspect.
* Each event rate uses all 16,384 trials. A column ending in `_mcse` contains its plug-in Monte Carlo standard error. Event counts remain authoritative even where a display rounds to 0% or 100%. [exact.json](exact.json) contains the completion and switch witnesses, ballot laws and indistinguishable groups on all probe subsets. [verdicts.csv](verdicts.csv) records the signed direction of the test, denominator and allowance. Status is per component. Verdict combines all components of a claim.

## Implementation

[common.py](common.py) fixes streams and batches. [loss.py](loss.py) uses integer partitions of 80,000 draws and the [M6a block contrasts](../m6a/analysis.py). [choice.py](choice.py) uses pooled proportions and accounts for numerator and denominator variation within blocks. [motives.py](motives.py) generates behavior separately from the analyst's table. It checks near-threshold posteriors with integer likelihood weights. [exact.py](exact.py) enumerates observations, completions and subsets. [study.py](study.py) uses unrounded count fractions for all verdicts.

The post-run [audit](audit.py) uses the original seeds and no imports from the generator or estimator. It independently recomputes the three-percent loss comparison, the salience example and the omitted focal rule using direct draw partitions, numerical integration for Student quantiles and likelihood ratios to M. Its agreement checks implementation against the same samples. The [tests](test_m6b.py) also use small separate fixtures and compare individual calls with integer likelihoods.

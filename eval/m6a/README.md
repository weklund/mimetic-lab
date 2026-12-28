# M6a · Synthetic rehearsal

[Research report](../models/m6a.md) · [Frozen plan](../models/m6a-design.md) · [Screens](screens.md) · [Power](power.csv) · [Decision ledger](verdicts.csv)

This package takes no participant files, credentials, network endpoints or API keys. It generates artificial records in memory. A visible ballot produces a local preview only. There is no survey host, consent service or delivery channel.

## Reproduce

From the repository root with Python 3.12 and an isolated environment, run

```sh
python -m pip install -r eval/e2/requirements.txt
python -m unittest eval.m6a.test_m6a -v
python -m eval.m6a --check
python -m eval.m6a.report --check
```

The first replay runs the four gates and all 31 designs using four workers. It compares every evidence file byte for byte. The second replays the independent loss check, verifies the 15 claim statuses and compares generated tables, ballot text and SVG. Neither check writes evidence. Use `--write` in place of `--check` only to regenerate the respective files. The report command preserves authored prose outside marked tables.

To inspect one artificial ballot and an incomplete experiment locally, run

```sh
python - <<'PY'
from pprint import pprint
from eval.m6a.design import assign, pool, screen
from eval.m6a.study import example
seats = assign(800, 16, 103, pool(25))
pprint(screen(seats[0]), sort_dicts=False)
pprint(example())
PY
```

### Portability of the worked example

Both hosted platforms flagged the initial full-precision JSON example. The example now prints up to 12 decimal places after inference. A [regression test](test_m6a.py) compares the unrounded intervals and naive estimate to the [original example](https://github.com/weklund/mimetic-lab/blob/f5934456b849f0e993fa62607c48860e18ef5895/eval/m6a/example.json), logs the maximum absolute deviation and requires it below 10⁻¹⁴. CI still compares all six serialized files byte for byte. The draws, inference, thresholds, trial counts, planning table, power table and decisions retain their original precision.

A [lightweight workflow](../../.github/workflows/audience-claims.yml) also checks the report on pull requests and main pushes that edit the claim map alone. A replay mismatch still fails on any byte difference. The log marks each diff longer than 1,800 characters as truncated.

## From assignment to decision

1. [design.py](design.py) forms disjoint blocks from two eligible nominations, balances option order and shuffles observers across slots. Keep the internal seat separate from the screen. Each response has an explicit status, including skip or withdrawal. A missing record fails validation so a broken export cannot quietly shrink the denominator. The fixture assumes consent for every visible response still present at lock.
2. [analysis.py](analysis.py) takes counts per block, source, arm and outcome. It sums the two sources within each arm, applies signed contrasts and computes block-level intervals. It inverts the Student distribution using a cosine integral. [Reference quantiles](https://www.itl.nist.gov/div898/handbook/eda/section3/eda3672.htm) and a hand-computed example check the scale. The naive comparison intentionally ignores dependence and incomplete follow-up.
3. [simulation.py](simulation.py) generates choices from the registered integer probabilities. Simulated observers are exchangeable within a slot type. Their ID and presentation order do not change the response law. The sweep omits IDs. [checks.py](checks.py) compares that path to decoding full observer records, shuffling their order and rescoring. Separate streams 106602 and 106603 supply the replay fixtures and example. Tests never consume a registered stream.
4. [study.py](study.py) applies the published thresholds with exact rational arithmetic. A refutation is a scientific outcome and passes CI when reproduced. A broken invariant or a replay mismatch fails CI. Two rows for L787 describe a single conjunction. The status column scores each component and the verdict column scores the claim. L774 has no score.
5. [sensitivity.py](sensitivity.py) independently reconstructs the loss case after the run. [report.py](report.py) links the post-run explanation, screens, power chart and tables to the archive.

## Archive conventions

* [checks.json](checks.json) records the exact gates. [example.json](example.json) shows all five outcome categories, display failures and missing-data endpoints for one synthetic experiment. A null point means the randomized data admit multiple means.
* [trials.json](trials.json) stores integer event counts and response totals by design. Arm order is PH, PS, VH, VS. Outcome order is target, alternative, explicit abstention, skip, withdrawal. Failures overlap those outcomes. Use the seed pair, batch size 128 and frozen code to regenerate individual experiments. No raw ballots are retained.
* [planning.csv](planning.csv) reports analytic normal approximations. [power.csv](power.csv) reports simulated probabilities as fractions. Minimum and maximum are average completion bounds before sampling uncertainty. They coincide on complete data. Bias is blank under missingness. Failure and missing shares use all assigned observers. The rate among shown observers is twice the overall failure share.
* Every event rate uses all 16,384 experiments, including undefined naive cases in the denominator. The naive-undefined column records their share. The suffix `_mcse` gives the plug-in Monte Carlo standard error √(p(1−p)/16,384). At zero observed events that estimate can be zero. The decision allowance remains positive. See [Morris, White and Crowther](https://discovery.ucl.ac.uk/id/eprint/10066118/1/2019%20-%20Morris%20-%20simulation%20studies%20tutorial%20-%20stat%20med.pdf) for simulation study design.

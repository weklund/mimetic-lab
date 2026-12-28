# M6d · Replaying The Burden of Commitment

[Report](../models/m6d.md) · [Preregistration](../models/m6d-design.md) · [Decisions](verdicts.csv) · [Milestone 45](https://github.com/weklund/mimetic-lab/milestone/45)

From the repository root, use Python 3.12 in an isolated environment. All observers, actions and records are synthetic. The exact comparison reads the [M6c history archive](../m6c/histories.csv).

```sh
python -m pip install -r eval/e2/requirements.txt
python -m unittest eval.m6d.test_m6d eval.m6d.test_audit -v
python -m eval.m6d --check
python -m eval.m6d.audit
python -m eval.m6d.report --check
```

The first replay regenerates seven files and checks their bytes. The separate audit reconstructs all laws and replays all 24 streams. The report check verifies the archive against the counts, statements against the registration, statuses against the ledger and tables and [figure](privacy.svg) against the archive. Use `--write` on the study or report only when intentionally replacing the corresponding outputs. A refutation passes CI if its recorded result reproduces.

## File guide

* [histories.csv](histories.csv) contains one exact distribution per cell. The 27 probabilities follow the order T, O, B at each decision with action last and varying fastest. T is the earlier reader's nominee. O is the other coordinator. B means insufficient evidence at either judgment and no sanction at the action stage. The private uptake setting is retained for public rows as a matching label. Null and hidden arms always use zero uptake.
* [effects.csv](effects.csv) contains arm probabilities and shown minus hidden differences. X, Y and Z indicate T at each stage. XY means naming T twice. Other means sanctioning O. Any action counts either sanction. Off counts sanctions against someone other than the second name, including sanctions following B. Withheld means X=T and Y=B. The signed W score is +1 for TBT, −1 for TBO and zero otherwise.
* [contrasts.csv](contrasts.csv) contains the exact results by rule, private uptake and record. Release is hold minus release under public commitment. Raw is public minus private under hold. Both use limited menus. Known scales the public judgment effect by the specified uptake ratio. Adjusted is the cross product difference C in probability squared units. Menu is open minus limited on the target sanction effect. Open and limited action comparisons use public hold. [swaps.csv](swaps.csv) varies the extra action probabilities in points for M and D after a challenge.
* [counts.jsonl](counts.jsonl) has one record per rule and budget setting. Eight vectors of aggregate counts follow the registered A, R, B, O pair order with hidden before shown. These letters identify pairs only. Columns follow the same history order as the exact archive. Each vector sums to 8,192 times N/8. The seed and draw domain allow the trial histograms to be regenerated.
* [power.csv](power.csv) records twelve event rates per series and their plug-in Monte Carlo standard errors. The two joint events require both positive calls in the same trial. Weak flags a nonpositive estimated initial shift in either A or B. It excludes no observations. In the null rule the adjusted comparison has no retention interpretation.
* [verdicts.csv](verdicts.csv) gives the 24 component decisions for 20 claims. A difference uses a signed count numerator. Status applies to each component and verdict combines all components of a claim. The comparison uses fractions before rounding.

## Implementation

[laws.py](laws.py) branches on shared reinforcement before revision and action. [exact.py](exact.py) checks the earlier archive, alternatives and menu assumptions. [sample.py](sample.py) uses inverse sampling, linked histograms and integer thresholds. [study.py](study.py) contains the decision rules. [Fixtures](test_m6d.py) check the estimators, including an independent calculation of the covariance from individual observations.

The post-run [audit](audit.py) has no study imports. It calculates probability flows into each judgment, uses different batches, rebuilds inverse tables by cumulative search and evaluates direct variances on proportions. The [tie regression](test_audit.py) checks that splitting equal counts over different history bins preserves ties. Verification on shared seeds checks the calculations. It supplies no independent evidence about people.

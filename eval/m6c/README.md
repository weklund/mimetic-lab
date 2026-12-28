# M6c · Replaying the linked synthetic experiment

[Report](../models/m6c.md) · [Locked design](../models/m6c-design.md) · [Verdicts](verdicts.csv) · [Milestone 44](https://github.com/weklund/mimetic-lab/milestone/44)

From the repository root use an isolated Python 3.12 environment. The study has no participant records, accounts or external services.

```sh
python -m pip install -r eval/e2/requirements.txt
python -m unittest eval.m6c.test_m6c -v
python -m eval.m6c --check
python -m eval.m6c.audit
python -m eval.m6c.report --check
```

The main replay runs the 30 streams on four workers and compares all six archive files byte for byte. The independent audit uses the registered seeds with a different implementation. The lightweight report check reconstructs the archive from counts, validates statements and statuses against the claim map, and checks the tables and [chart](screens.svg). The two commands supporting `--write` replace their own outputs only when explicitly requested. Ubuntu and macOS run the full checks. Claim-only changes trigger the [lightweight workflow](../../.github/workflows/audience-claims.yml). A refutation passes CI when its recorded result reproduces.

## Reading the files

* [histories.csv](histories.csv) has one row per exact law. After the seven conditions come 27 probabilities as fractions in the order T, O, B at each choice, action last and varying fastest. T is the assigned target, O the alternative and B insufficient evidence for the first two decisions or no action for the last. B is observed. The null rule ignores the nominal uptake level.
* [contrasts.csv](contrasts.csv) gives VH (hidden), VS (shown) and delta (VS minus VH). The columns x, y and z indicate T at the first judgment, second judgment and action. The columns tt, to and tb record transitions from T. The column ttt requires T on all three. Other means sanctioning O. Any action counts either sanction. The final columns condition on initially naming T. Differences between those conditional rates are descriptive.
* [loss.csv](loss.csv) evaluates 1%, 3% and 5% missing follow-ups separately for the two marginal outcomes. The column zero_at is the fraction of loss at which the identified interval first touches zero.
* [counts.jsonl](counts.jsonl) has one line per stream with seed, draw domain, counts over 16,384 trials and four arrays of 27 aggregate history counts. The arrays order cells as neutral VH, neutral VS, strong VH, strong VS. Each sums to trials times N/4. The history order matches the CSV. Use the seed to reconstruct within-trial variation. Summing the arrays alone cannot recover the test decisions.
* [power.csv](power.csv) gives unconditional positive call rates for all ten events with plug-in Monte Carlo standard errors. Persistence, linked, action, triple and any_action use neutral evidence. Residual and strong_y use contrary evidence. Resistance compares corrected action with half the neutral action effect. Simple combines three positive calls within a trial. Strict adds resistance. Neither requires the linked or triple call.
* [verdicts.csv](verdicts.csv) has 30 components for 20 claims. For a difference the numerator is the difference in call counts. Exact checks score zero or one. Status applies to the component. Verdict applies to the full conjunction. The decision code compares fractions before rounding.

## Checks on implementation

[laws.py](laws.py) follows each latent branch through reconsideration, revision and action. [sample.py](sample.py) indexes the exact discrete inverse distribution and computes trial histograms and integer thresholds. [study.py](study.py) freezes the comparisons and archive format. [Tests](test_m6c.py) include separate random fixtures, withdrawal with unchanged marginal judgment, redirected action, zero variance, conjunctions and allowance boundaries.

The post-run [audit](audit.py) constructs the joint laws directly by initial and provisional answer, independently of the branching code. It uses cumulative search, batches of 256 and direct normal statistics on proportions to recompute every event and aggregate history count in five selected streams. This checks arithmetic and reproducibility under shared assumptions. It adds no independent empirical evidence.

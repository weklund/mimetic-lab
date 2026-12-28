# Replaying M6g

[Report](../models/m6g.md) · [Design](../models/m6g-design.md) · [Evidence and limits](evidence.md) · [Claim map](../../claims/claims.yaml)

From the repository root, using Python 3.12 and its standard library only, run

```sh
python -m unittest eval.m6g.test_m6g -v
python -m eval.m6g --check
```

No network or data credentials are needed. The replay reads only files in the repository. To regenerate the six derived CSVs in a scratch checkout use `python -m eval.m6g --write`. This does not rewrite the two inputs, the report, registration or claim map.

## Audit trail

1. [Register](https://github.com/weklund/mimetic-lab/commit/e29da2b18305409c18032e4621b6c843e0772b5b) the exact comparisons, gate definitions, exposure rule and shortlist before the source review.
2. [Freeze](https://github.com/weklund/mimetic-lab/commit/46bbc7f89436dc7af88576769f84520b4a83efe7) the source ratings, access log, enumeration, screening code and tests before scoring.
3. [Archive](https://github.com/weklund/mimetic-lab/commit/e177248ede7fa3d1747f45bb78a033fdcd81bc37) the aggregate counts, witnesses, completions, exact decisions, screening results and sensitivity check. No candidate records are part of this archive.

## What the code checks

* [exact.py](exact.py) enumerates all binary columns V, D, W and A over the eligible people. It compares rational distributions with a separate count by support and multiplicity. [frames.csv](frames.csv) includes the number of identical V and A columns, the subset with distinct V, D and W laws (`alias_distinct`), and the deletion and mixture checks. The last two apply only to separating triples. Zeroes on other rows mean no checks of that kind were scheduled.
* [witnesses.csv](witnesses.csv) gives one V = A example per size with distinct V, D and W distributions. Read each cell as a bit string, preserving leading zeroes. Each position indexes one hypothetical person. [completions.csv](completions.csv) holds selected flags fixed and lists every pair of missing alternatives. [verdicts.csv](verdicts.csv) covers only L902 through L908. Enumeration did not sample a human population.
* The [route ratings](ratings.csv) and [proposal requirements](requirements.csv) are manual inputs keyed to the [evidence log](evidence.md). [screen.py](screen.py) checks the shortlist, allowed values, required fields and the seven synthetic L901 components in both [M6f](../m6f/README.md) archives. [routes.csv](routes.csv) distinguishes unknown fields from documented incompatibilities. In [decision.csv](decision.csv), `common` covers P1 prerequisites only. Advancing P1 also requires an eligible source. The effective row applies quarantine first. The documentary row ignores quarantine for sensitivity only.
* [The checker](__main__.py) compares the six files byte for byte and checks the registered statements, map statuses and report tables. Code cannot certify the blindness of a human or automated reader, interpret a primary text or establish a right to use records. Those judgments remain open to review.
* [Post-review calculations](supplement.py) check the extended counts, unequal group example and four sensitivity scenarios against the original inputs. They leave the six archived files unchanged.

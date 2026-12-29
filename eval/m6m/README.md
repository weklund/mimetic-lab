# M6m · Exact replay

[Design](../models/m6m-design.md) · [Results](../models/m6m.md) · [Lean source](../../lean/SackTheorem/Separation.lean) · [Guards](../../lean/SackTheorem/SeparationAxiomAudit.lean)

From the repository root with Python 3.12 and the standard library, run

```sh
python -X warn_default_encoding -W error::EncodingWarning -m unittest eval.m6m.test_m6m -v
python -X warn_default_encoding -W error::EncodingWarning -m eval.m6m --check
```

The only earlier data input is [M6l's artificial pair counts](../m6l/pairs.csv). The checker recomputes the following archives, compares bytes and verifies the summary tables in the report, registered statements, claim statuses and presence of the axiom guards. Use `python -m eval.m6m --write` only to regenerate the five CSV files.

* [pairs.csv](pairs.csv) covers all ordered column pairs at each size, including self-pairs. The two error counts check separate equivalences.
* [gaps.csv](gaps.csv) gives every observed gap and its exact frequency. Each size totals 9ⁿ. A zero gap indicates no fixed strict direction.
* [margins.csv](margins.csv) records the minimum, how many separated pairs attain it, the theoretical value, the fixed construction's value and the first ordered witness. Read the final two columns as strings to preserve leading zeros. On a singleton the positive minimum is undefined.
* [quotas.csv](quotas.csv) counts subsets of each size, the intersection with the all-clear law and the number of people with both strict signs.
* [verdicts.csv](verdicts.csv) records the three finite decisions and first failure per claim if present.

For the proof checks use the [pinned Lean project](../../lean/README.md#building).

```sh
cd lean
lake build
```

The root imports the proof and audit modules. Lean checks the statements for arbitrary finite rosters. The Python implementation independently checks the registered finite cases. There is no formal proof connecting the two implementations.

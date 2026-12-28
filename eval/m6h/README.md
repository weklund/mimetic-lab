# M6h · Exact checks

[Design](../models/m6h-design.md) · [Results](../models/m6h.md) · [Lean](../../lean/SackTheorem/MissingComparison.lean)

From the repository root, use Python 3.12 and the standard library.

```sh
python -X warn_default_encoding -W error::EncodingWarning -m unittest eval.m6h.test_m6h -v
python -X warn_default_encoding -W error::EncodingWarning -m eval.m6h --check
(cd lean && lake build)
```

The checker uses only artificial counts and the earlier [L906 archive](../m6g/completions.csv). There is no reader for candidate data. `--check` regenerates six CSVs in memory, checks the bytes, verifies the registered wording and statuses, checks for the corresponding Lean guards and compares the report tables. Run `python -m eval.m6h --write` only to regenerate the six tracked files. It leaves the report, claims and registration untouched. The Lean build checks the actual proofs.

* [pairs.csv](pairs.csv) compares extrema, widths and signs over all registered pairs. Explicit binary assignments give one set of scores per event. The Cartesian product adds weighted scores exactly, in units of 1/360. All roster sizes divide 60, and each weight denominator divides 6. The checker rejects any inexact conversion.
* [reveals.csv](reveals.csv) re-enumerates the fixed-size events after revealing either bit. The test compares the remaining scores and both endpoint changes.
* [completions.csv](completions.csv) records every pair of hidden marked counts for L906 and the unequal example. The joint quota applies only to L906.
* [weights.csv](weights.csv) compares the two fixed weighting rules and the mixed comparison on complete rosters.
* [limits.csv](limits.csv) gives the largest observed distance across the grid and both distances in the mixed fixture at each multiplier. Each weighted case has its own error tolerance.
* [verdicts.csv](verdicts.csv) records L914 through L918. The theorem decisions L909 through L913 require the separate [Lean audit](../../lean/SackTheorem/MissingComparisonAxiomAudit.lean).

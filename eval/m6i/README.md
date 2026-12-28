# M6i · Reproduce the comparison bounds

[Registration](../models/m6i-design.md) · [Research report](../models/m6i.md) · [Lean proof](../../lean/SackTheorem/ConnectedComparison.lean)

Use Python 3.12 with the standard library. Run from the repository root.

```sh
python -X warn_default_encoding -W error::EncodingWarning -m unittest eval.m6i.test_m6i -v
python -X warn_default_encoding -W error::EncodingWarning -m eval.m6i --check
(cd lean && lake build)
```

The checker generates artificial inputs and reads the four earlier [L906 rows](../m6g/completions.csv). It has no reader for candidate outcomes. `--check` recomputes the five registered CSVs and the post-review supplement, compares their bytes and verifies the report rows, registered statements, claim statuses and presence of the named guards. The Lean build verifies the proofs and the [axiom guards](../../lean/SackTheorem/ConnectedComparisonAxiomAudit.lean). To regenerate the six tracked CSVs, use `python -m eval.m6i --write`.

## Two calculations

[Direct enumeration](exact.py) assigns flags to each appearance, then enumerates subsets of distinct identities. It looks up each event score by counting the marked people in its roster. Separately the checker calculates each person's contribution, sums it over a marked set and ranks contributions for each exact quota. The unit is 1/360. Roster sizes 1 through 6 divide 60 and weight denominators divide 6. An inexact conversion raises an error.

* [linkage.csv](linkage.csv) counts assignments after linkage, both bit values per free reveal and cases losing at least one score relative to independent appearances.
* [quotas.csv](quotas.csv) counts narrower intervals and point identification for each m and q. The column `lost_both` counts cases moving from both strict signs to at most one. A remaining endpoint may be zero.
* [families.csv](families.csv) groups all restrictions on the three-person example by the number of permitted assignments. The empty family has no endpoints.
* [examples.csv](examples.csv) lists each allowed marked set. A dash denotes nobody marked. An infeasible row gets blank bounds.
* [verdicts.csv](verdicts.csv) records L925 through L929 separately. The proof decisions L919 through L924 are in the [claim map](../../claims/claims.yaml).

[Zero-weight supplement](zero-weights.csv) repeats the L921 check after review. The original claims and five registered archives stay unchanged. The last column counts families where requiring everyone marked or everyone clear gives at least one wrong endpoint decision.

All grid points are labeled. Case numbers within each m start at one in the order returned by `rosters`, then the two observed triples and then the weight pair. Family indices start at zero in order of increasing cardinality and then combinations of the ordered assignments. There is no randomization.

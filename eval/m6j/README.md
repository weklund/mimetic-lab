# M6j · Reproduce The Uncertain Identity

[Registration](../models/m6j-design.md) · [Report](../models/m6j.md) · [Model](model.py) · [Decisions](exact.py)

Run from the repository root on Python 3.12. All checks use the standard library.

```sh
python -X warn_default_encoding -W error::EncodingWarning -m unittest eval.m6j.test_m6j -v
python -X warn_default_encoding -W error::EncodingWarning -m eval.m6j --check
```

The checker reconstructs the archives in memory, checks their bytes and verifies the report tables, registered statements and claim statuses. To regenerate the six CSVs and JSON archive use `python -m eval.m6j --write`. The only earlier input tables are the artificial [L906](../m6g/completions.csv) and [M6i](../m6i/examples.csv) fixtures. No candidate data or random seeds enter the calculation.

## Reconstruct a case

The two sizes count alternatives only. Position numbers start at zero, with all alternatives from the first event followed by all those from the second. An edge [0,2] links appearances 0 and 2. Each link joins two events. A selection is separate from these positions and always counted in its event's denominator.

The generator traverses size pairs in lexicographic order, then matching size and edge combinations, then binary flag vectors and the legal errors, then masks, selected flags and weights in the registered order. Every case receives both disclosures. Equalities are enforced by sharing one flag per linked person and independently checked by filtering all slot vectors. For a change, count disagreements directly. Reconstruction never receives the true disputed edge. Scores use units of 1/36 and are checked against rational event arithmetic.

* [Outcomes](outcomes.csv) compare reported stability with the reference. Flag loss includes contradictions. Empty, outside and gap are disjoint reasons the true score is absent. A strict reversal requires a nonzero true score and every feasible score strictly on the other side of zero.
* [Repairs](repairs.csv) compare uncertainty sets with the reported result. All candidate edits of the relevant type are considered. The Q2 confirmed correction requires one addition. The optional correction permits none.
* [Controls](controls.csv) isolate empty masks without a total and full masks with and without a total. Empty results have no endpoints.
* [Paired totals](totals.csv) track reversals exposed or created when a correct appearance total is disclosed. [Counterparts](counterparts.csv) pairs discordant Q1 cases with Q3, counting both modes together once.
* [Decisions](verdicts.csv) count failed checks by claim. [Witnesses](witnesses.json) stores the first example in generator order for each required existence check and the first counterexample per failing rule. Null observations are hidden. The Q2 corrected score set uses a confirmed omission. A paired example includes its second reconstruction under `with_total`. An empty score list means infeasible.

The counts are over labeled artificial cases. Repeated observation patterns are intentional. The 86,784 evaluations comprise 43,392 pairs, with a shared subset of observations between Q1 and Q3.

# Reproduce M6q

[Registration](../models/m6q-design.md) · [Report](../models/m6q.md) · [Proof](../../lean/SackTheorem/VoteSwitches.lean) · [Axiom checks](../../lean/SackTheorem/VoteSwitchesAxiomAudit.lean)

Run from the repository root using Python 3.12 and the standard library.

```sh
python -m unittest eval.m6q.test_m6q -v
python -m eval.m6q --check
python -m eval.m6q.audit
(cd lean && lake build)
```

No candidate data, network calls or sampling enter the Python checks. The checker compares all ten artificial CSVs byte for byte and checks the registration digest, statements and statuses, axiom guard coverage, root import and four report tables. Only Lean checks proof dependencies. The optional `--write` mode replaces all ten CSVs.

## Read one record

The target cannot vote. The low c bits of the two vote vectors refer to the same people. Higher positions belong to separate leavers and entrants, even if a bit index coincides. A set bit means yes. For example, with two continuers, the following histories have the same sizes, overlap and tallies.

```python
from eval.m6q.ballots import Record, transition

print(Record(4, 2, 2, 2, 2).bounds())
for initial in (0b0011, 0b0101, 0b1100):
    print(transition(initial, 0b11, 2))
```

The table order is K (yes twice), J (gained), R (lost), H (no twice). Thus X = K + R, Y = K + J and T = J + R. The output gains above are 0, 1 and 2.

## Archives

* [records](records.csv) has one row per n, m, c, a, b (first size, last size, overlap, first yes, last yes). Vectors counts labeled pairs. Tables counts distinct transition tables within that row. L,U and P,Q are the continuing support windows. J,R,T are space-separated attainable values. Gap flags a hole in T. Coarse bounds on J ignore overlap. Narrowed compares widths before and after revealing c.
* [coverage](coverage.csv) totals the grid. [examples](examples.csv) preserves the proposed case and first examples. [thresholds](thresholds.csv) records minimum departures with unchanged votes for initially retained targets. A dash means unattainable.
* [departures](departures.csv) covers flips with no entrants, including fixed electorates. Unchanged means zero changes are feasible, forced means J must be positive and ambiguous means J has several possible values. Eligible requires at least two final voters. All rows count distinct tally records.
* [formats](formats.csv) compares sizes and tallies, adding rosters, adding the anonymous transition table and complete linked votes. The denominator changes with the observation. J,R,T and both count rows identifying each quantity exactly.
* [supplements](supplements.csv) covers 16 subsets of X,Y,K,T in each of five domains. A dash means no added fields. [minimal](minimal.csv) retains inclusion-minimal sufficient subsets for the ordered pair (J,R). [witnesses](witnesses.csv) gives two K,J,R,H tables per insufficient combination. The visible numbers follow the field order in extra.
* [verdicts](verdicts.csv) keeps all seven finite decisions, including the first failed condition of each refutation.

## Cross-checks

[ballots.py](ballots.py) compares individual changes directly with bitwise intersections on every ballot pair. It separately counts partitions of the overlapping voters and independent allocations of the two outside counts. [records.py](records.py) groups the possible transitions by visible fields. [experiment.py](experiment.py) evaluates the registered conditions. [audit.py](audit.py) imports none of them. It enumerates continuing margins X,Y and their feasible intersection K, verifies the archived supports and bounds, reconstructs both directions from net and total changes, and verifies all supplements and ambiguity witnesses.

The grid gives one canonical labeling per overlap. It supplies neither population weights nor a distribution over voting behavior. Even anonymous transition statistics require correct linkage.

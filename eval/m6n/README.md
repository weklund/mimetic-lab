# M6n · Exact replay and screening

[Design](../models/m6n-design.md) · [Results](../models/m6n.md) · [Lean](../../lean/SackTheorem/ChoiceTest.lean) · [Guards](../../lean/SackTheorem/ChoiceTestAxiomAudit.lean)

From the repository root with Python 3.12 and the standard library, run

```sh
python -X warn_default_encoding -W error::EncodingWarning -m unittest eval.m6n.test_m6n -v
python -X warn_default_encoding -W error::EncodingWarning -m eval.m6n --check
```

The checker regenerates seven CSVs in memory, compares every byte and checks the report tables, registered statements, claim statuses and presence of axiom guards. Use `python -m eval.m6n --write` only to regenerate the files. Run `lake build` from [lean](../../lean/README.md#building) to check the actual proofs and axiom dependencies.

## Screen an artificial design

[screen.py](screen.py) takes a small finite universe of possible records. Each record gives two exact probability vectors in the **same roster order** and a tuple of binary facts available for independent verification. Both explanations allow every listed record. Include all admissible records before using the result. No outcome column is needed.

Here two binary facts together reveal which of two people rule A favors. Rule B is uniform. Run this example from the repository root.

```python
from itertools import product
from eval.m6n.certificates import law
from eval.m6n.screen import Record, minimum, plans

records = [
    Record(law(2, 1 << (i ^ j)), law(2, 0), (i, j))
    for i, j in product((0, 1), repeat=2)
]
for plan, cells in plans(records):
    print(plan, all(bool(c.certificate.score) for c in cells))

result = minimum(records)
if result is None:
    print("No plan covers every answer")
else:
    plan, cells = result
    for cell in cells:
        print(plan, cell.answer, cell.certificate.score)
```

The minimum is (0, 1). Either bit alone leaves both possible favorites. With both bits, equal answers favor the first person and unequal answers the second. The tuple () means no checks are needed when returned as a plan. `None` means even checking everything fails. Plans are tried in increasing size, then lexicographic order. Use `plans` to examine ties, alternative checks and failed cells.

* In `law(n, mask)`, bit i marks person i with 0-based indexing. Mask 0 uses the uniform fallback. For other models supply probability tuples directly with integers or `fractions.Fraction`. Floating-point inputs are rejected.
* A passing cell gives `score` with the smallest expected value under A strictly above the largest under B. Scores need not be unique or optimal. A failed cell gives `left` and `right` mixture weights in `cell.indices` order. Each sums to one. Their average laws agree exactly.
* Choose the plan before answers. Use the predeclared score for the actual answer before selection. This tool assumes truthful checks and one observation. It cannot certify the provenance, completeness, plausibility or statistical power of the input design.

## Why the calculation terminates

[certificates.py](certificates.py) works with the convex hull of pairwise law differences. It contains zero exactly when two mixtures agree. In one direction subtract the two mixtures using product weights on pairs. In the other, take the row and column sums of a mixture of differences.

The nearest point to zero lies in the relative interior of a simplex of affinely independent differences. At most n points are needed because all differences have coordinate sum zero. At that interior point the displacement from zero is orthogonal to every direction in the simplex. The solver enumerates those small subsets and solves the corresponding rational linear systems. A zero vector yields matching mixtures. A nonzero nearest vector v satisfies v·d ≥ v·v > 0 for every difference d, by moving toward d and minimizing squared distance. The solver can stop at **any** verified strict score. It never treats exhaustion as proof of overlap. The search is combinatorial and intended for small rosters and check menus.

For the family grid a second calculation solves directly for the two mixing weights in the closed unit square. A feasible intersection has a vertex formed by two of the equality or boundary lines. The boundaries handle coincident segments and point cases. For the two-person record grid every first-person probability is a multiple of 1/2. Closed intervals with these endpoints intersect exactly when they share at least one such value.

## Files

* [families.csv](families.csv) counts each ordered pair once. [examples.csv](examples.csv) contains the two fixed examples and the first overlap without a common pure law.
* [certificates.csv](certificates.csv) gives every pair, the simplest working class and one verified certificate. The fields a and b list **decimal bit masks** separated by spaces, one per law. The certificate is a score in roster order or weights in the listed law orders. A dash indicates an unused field. Group and person labels come from separate indicator checks.
* [plans.csv](plans.csv) counts cases passing each fixed plan. [budgets.csv](budgets.csv) gives minimum costs and first examples. Codes give twice the probability of the first person in record order 00, 01, 10, 11. The empty plan is shown as a dash.
* [quotas.csv](quotas.csv) covers every count, including zero and full. For each cell a strict coordinate or a matching equal mixture certifies the verdict.
* [verdicts.csv](verdicts.csv) records the first failed comparison for any refuted finite statement.

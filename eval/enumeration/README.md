# Opinion Dynamics Enumeration

Small network opinion dynamics for O5, O6, O7, the [M4a side-taking checks](../models/side-taking.md), [M4b tipping points](../models/tipping-point.md) and [M5, The First Stone](../models/first-stone.md).

Part of issue #14 item 2.

## Modules

- `graphs.py`: Generate all connected simple undirected graphs on n nodes
- `majority.py`: Binary and vertex-valued majority rule dynamics
- `voter.py`: Voter model under different schedules
- `generate_report.py`: Generate the enumeration report
- `test_enumeration.py`: Tests verifying O5, O6, O7 properties
- `test_side_taking.py` checks L1 and L3-L5 against vertex-valued H1 and a separate deletion calculation. Its tests run under the same discovery command.
- `test_first_stone.py` checks L8 and L9 against E0, including the two rival choices on the same four-person clique.

## M5b update orders

[Results](../models/update-order.md) compare simultaneous H1, repeated permutations and arbitrary fair schedules on matching withdrawals. `test_update_order.py` regenerates the [census](update-order-results.json). Replay the five-person example or regenerate the results from the repository root.

```sh
python -m eval.enumeration.update_order --case G30 0 1 3 1
python -m eval.enumeration.update_order --write
```

## E0 census and replay

The [E0 design](../models/e0-design.md) fixes the counting rules. [Results](../models/tipping-point.md) cover all 142 connected graph representatives with legal starts. The [agent table](e0-agents.csv) identifies the vertex, its degree, gains, losses, changes of victim and first positive example. The [JSON](e0-results.json) keeps the no-low control separate from the n individual placements.

```sh
python -m eval.enumeration.e0 --case G135 103031
python -m eval.enumeration.e0 --write
```

The first command prints one case. The second regenerates both committed evidence files. `test_e0.py` compares the entire census in memory, including the applicable T1 and T2 checks.

## Running Tests

```bash
python3 -m pip install networkx
python3 -m unittest discover -s eval/enumeration -p 'test_*.py' -v
```

## Generating the Report

```bash
python3 -m eval.enumeration.generate_report > eval/enumeration/REPORT.md
```

## What the Tests Verify

1. **O6 named configurations**: The three split fixed points are verified
2. **O5 period bound**: All trajectories reach fixed point or 2-cycle (fails if period > 2 found)
3. **O7 schedule dependency**: Voter model unanimity depends on schedule
4. **Enumeration completeness**: Graph counts match known values
5. **Side-taking** checks the H1 fixed points, cascade criterion, paired visibility contrast and immediate deletion bounds on finite cases.

## Epistemic Status

The [enumeration report](REPORT.md) covers O5, O6 and O7. The [side-taking checks](../models/side-taking.md#verification-and-limits) cover L1 and L3-L5 on finite cases. Their universal statements rely on the [Lean proofs](../../lean/SackTheorem/SideTaking.lean). E0 reproduces L7 and exercises finite cases of L6. [L6’s proof](../../lean/SackTheorem/TippingPoint.lean) states its own conditions. Passing these tests cannot establish G4, G6 or Girard’s broader theory.

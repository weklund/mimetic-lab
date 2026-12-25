# Mimetic Lab

A laboratory for experiments in mimetic theory and computational social science.

The question, the method, the milestones, and the process are in [`ROADMAP.md`](ROADMAP.md) (proposed). The claims under test, each with what would make it fail, are in [`claims/claims.yaml`](claims/claims.yaml); the scheme is [`claims/README.md`](claims/README.md). Nothing in this repository is evidence that Girard's anthropology is true; see the epistemic limit in the claim map.

## Projects

### Formal Verification: Sack's Mimetic Theory ([`lean/`](lean/))

Lean 4 formalization of theorems from Graham Alexander Sack's "Geometries of Desire: Simulating Rene Girard's Mimetic Theory" (2021).

**Main result**: Theorem 1 (Convergence of Desire). In equilibrium, all nodes in a minimum mutual mediator set have the same object of desire. This is agreement at a fixed point, not a claim that any dynamics reach it. Theorems 1 to 5 are proved in Sack's wording; one weak-component corollary (claim S4) is stated.

See [`lean/README.md`](lean/README.md) for status, how "proved" is checked, build instructions, and epistemic limitations. Claims S1 to S4 in [`claims/claims.yaml`](claims/claims.yaml) record what each proof does and does not establish.

### Reproduction: Black 2026 ([`eval/`](eval/))

An evaluation contract ([`eval/contract.md`](eval/contract.md)), a trial schema, judges, and archived traces for reproducing Maxwell Black's 2026 simulation tables from his unmodified code at a pinned commit. A judge PASS is a statement about Black's model, and upgrades a B claim only.

### The lab's own model ([`eval/models/`](eval/models/))

**Next milestone · [M5b, does dissent survive update order?](eval/models/update-order.md)** The same withdrawal on a five-person tree can restore the original victim, select someone else or leave a permanent split. [Lean proofs](lean/SackTheorem/UpdateOrder.lean) and a [census](eval/enumeration/update-order-results.json) cover sequential convergence, victim selection and order independence (L10 to L12).

[M5, The First Stone](eval/models/first-stone.md). When nobody names a target, copying alone cannot introduce it. How far can one new accusation travel? Can a single withdrawal break unanimity even if the dissenter rejoins immediately? The [Lean proofs](lean/SackTheorem/FirstStone.lean) give the propagation bound and the exact condition for one-round recovery (L8 and L9).

[M4b, tipping points](eval/models/tipping-point.md). Lowering one person's threshold can create unanimity, undo it or change the victim. The [Lean proof](lean/SackTheorem/TippingPoint.lean) characterizes a class of cascades. The [E0 census](eval/enumeration/e0-results.json) covers every legal start on connected graph representatives through six vertices (L6 and L7).

[M4a, side-taking](eval/models/side-taking.md). Can we tell whether agreement came from independent judgments or from watching others? [Lean proofs](lean/SackTheorem/SideTaking.lean) and [enumeration tests](eval/enumeration/test_side_taking.py) cover fixed points, cascades, a paired visibility experiment and the immediate effect of expulsion (L1, L3-L5).

The [four-stage model](eval/models/minimal-model-v0.md) specifies the wider experiments. Its stochastic emergence claim L2 and the durability of peace remain open.

## License

MIT License, Copyright (c) 2026 Wes Eklund

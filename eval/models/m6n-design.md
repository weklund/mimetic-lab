# M6n · From Separation to a Test

[Milestone 55](https://github.com/weklund/mimetic-lab/milestone/55) · [Base after #115](https://github.com/weklund/mimetic-lab/tree/95f3705e590a4f21be87a2a67aeae9d675ea609e) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Identification #68](https://github.com/weklund/mimetic-lab/issues/68)

## Timing and boundary

Register the statements, examples, grids and decisions publicly before implementing Lean proofs or running M6n enumeration. [M6m](m6m.md) already gave the quota example, including the equal mixture with three people and one mark. The separation principle for convex sets is standard mathematics. The proposed constructions below are analytical predictions selected in advance. We have inspected library availability. This is a mathematical follow-up with no claim of historical priority or prospective human prediction.

Use artificial inputs only. Keep P1 suspended, both M6g and both M6l quarantines intact, G5 provisional, L959 refuted and L774 stated. No candidate documents, outcomes, recruitment or spending of the single M6 test.

## Observation model

There is one recorded choice from a finite nonempty roster with common, equally visible alternatives. Fix all information available to the observer before choice. A rule allows a nonempty finite family of probability vectors on that roster. In examples, a completed column marks a subset and chooses uniformly from it, using the full roster when empty. Use each distinct law only once. A joint restriction can couple the hidden flags.

M6m compared possible vectors one completion at a time. Here the mix of hidden records can vary across otherwise comparable cases, separately under each explanation. Every convex combination of its vectors is allowed, including single vectors. No prior is imposed. Equality of mixtures means equality of the observed choice distribution under some allowed weights. It says nothing about a common fixed distribution of hidden records, repeat choices with a persistent hidden state or additional observations.

A test here is a fixed real number per selectable person, with expected score strictly higher on one side for **every** pair of laws. Negating scores reverses the orientation. A group test scores membership as one and everything else as zero. A person test uses a singleton. The guarantee concerns an expectation across comparable cases. It carries no significance threshold, error rate, study power or diagnosis of an individual choice.

## Three questions

1. **Can a group succeed when every person fails?** Establish the indicator criterion and the hierarchy. On people 0, 1, 2, 3 let A allow either singleton 0 or singleton 1, and B either singleton 2 or singleton 3. Test group {0,1}. Then let A allow {2} or {1,3} and B allow {1} or {0,2}. Test weights (0,1,2,3) and every group in both orientations. In each example a listed set means uniform choice on that set.
2. **When is discrimination impossible?** Prove the equivalence between a strict score and disjoint convex hulls for arbitrary nonempty finite families. Prove that the order extends to mixtures. An overlap must admit a common observed law. A score certificate must give actual per-person numbers. Include the quota against uniform as a negative control.
3. **Which facts restore a distinction?** A hidden record x specifies one law A(x) and one B(x). A check truthfully reveals a pre-choice binary fact about x from an independent source. Both explanations allow all records and the same check answers for each record. Choose a subset of checks before observing any answer. A successful plan supplies an answer-dependent score before choice in every nonempty cell of records with the same checked bits. Call a record subset ambiguous if the convex hulls of its two sets of laws intersect. A check splits a subset if it takes both values there. Prove the criterion for every fixed plan and every nonnegative integer budget, including infeasibility. Determine the minimum for an otherwise hidden interior quota against uniform. A verified fact has unit cost. No adaptive checks, faulty answers or statistical independence between flags are assumed.

## Registered statements

* L968. For two finite families of choice laws, a fixed group works exactly when its indicator score strictly separates their possible expectations in one orientation. A single person is a special case. There are four-person uniform-support families for which a group works and no person does.
* L969. There are four-person uniform-support families admitting a strict numerical score while every group fails in both orientations.
* L970. For any two nonempty finite families of distributions on a finite roster, a real score with strictly higher expected value for the first family on every pair exists if and only if their convex hulls are disjoint. Such a score separates arbitrary mixtures, and intersecting hulls permit identical observed distributions.
* L971. For finite nonempty hidden records and finite binary checks, a fixed plan permits a strict score after every attainable answer exactly when it splits every nonempty subset of records on which the two mixture sets intersect. The least feasible number of checks is the least size of such a plan, including the possibility of no feasible plan.
* L972. Against the all-clear rule, a hidden set of exactly k marked people on a roster of size n with 0 < k < n admits no strict score without verification. Checking the mark of any one fixed person suffices for every answer, so the minimum is one.
* L973. On the registered family grid, named, group and score tests are nested. Both four-person witnesses have the specified strict differences in which tests work, and disjoint pure families can still share a mixture.
* L974. Every ordered pair on the registered family grid has exactly one of a strict score certificate and a common mixture certificate. The classification agrees with an independent test of intersection.
* L975. On the registered four-record binary grid, direct conditional scoring and splitting all ambiguous subsets agree on every plan and minimum. Zero, one, two and impossible all occur.
* L976. For every registered roster and interior quota, the equal mixture of the hidden supports is uniform, every single membership check works and the minimum is one. Neither endpoint admits a working plan even after full disclosure.

## Exact verification

* **Families.** For n = 1 through 4 use the 2ⁿ − 1 nonempty supports and every one- or two-element subset of those laws. Include all ordered pairs, identical families and shared endpoints. Compare all singletons, all groups (including empty and full) and real scores. Check pure disjointness separately. Report mutually exclusive counts by strongest restriction that works, including overlap with and without a common pure law. Retain the two fixed examples and at least one disjoint pure pair defeated by mixing.
* **Certificates.** Construct and check an explicit separating score or two equal mixtures per pair. Check intersection separately by solving for a point common to the two closed line segments, counting a singleton as a collapsed segment. Cover endpoints, parallel and degenerate cases. Never infer that a score is impossible from a failed numerical search. Retain exact example certificates and a deterministic replay of every check.
* **Checks.** Use four hidden records 00, 01, 10, 11. Each rule independently maps them to any of the three distinct two-person laws. Compare every ordered pair of maps, all four plans, each attainable answer and all 15 nonempty record subsets. Compute the direct test using the ranges of probability of the first person, allowing direction to depend on answers. Compute the splitting criterion separately. Report counts and a witness for each minimum including impossible.
* **Quota.** For n = 2 through 7 and k = 0 through n use every k-subset as a record. Compare its law with uniform. Check the equal mixture exactly, and group records under all 2ⁿ verification plans by the revealed membership bits. Check each answer by a strict person contrast or an explicit shared mixture. Report plan counts, answer counts and minima, including endpoints.

Use integers or rational arithmetic only. No sampling, tolerances, fitted parameters or empirical frequency interpretations. Include a usable procedure for screening artificial records before opening outcomes. Require an independent interpretation of the score and checks before a future application.

## Decisions

L968 through L972 each require all clauses in the pinned Lean build with individual axiom guards. Mark proved-in-lean only after the build passes. L973 through L976 are independent finite checks. Mark reproduced only on complete agreement with every clause. A confirmed counterexample refutes a statement. An incomplete check stays stated. Retain first failures and all decisions, investigate discrepancies between models and disclose any corrections. Do not change earlier claim records.

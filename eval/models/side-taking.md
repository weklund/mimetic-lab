# M4a · Shared judgment and visible choices

**Can we tell whether agreement came from a shared judgment or from seeing other people's choices?** One complete snapshot can be ambiguous. A better observation is who switches after exposure, with the evidence and initial choices held fixed.

This is a deterministic intervention in [stage 4b](minimal-model-v0.md#3-process-overview-and-scheduling). The [claim map](../../claims/claims.yaml) separates fixed points (L1), cascades (L3), identification (L4) and the immediate effect of removal (L5). The intervention supplies a starting response. [E2](e2.md) separately tests L2 with no starting targets under stochastic H3.

## Paired visibility test

Use six people. Person 0 is the candidate victim. A target vector gives each person's choice in order from 0 to 5. The initial assignment `(1,2,3,4,5,0)` is a derangement, so everyone targets a distinct other person. After a common report, people 1 and 3 directly switch to 0. Person 5 already targets 0. The recorded private choices are now `(1,0,3,0,5,0)`. People 2 and 4 are the only eligible holdouts.

Hold that vector fixed. A visibility link lets two people observe each other's choices. They can target people outside their visibility neighborhood. In H1, all agents update at once. They adopt a strict majority of their neighbors' targets unless it is themselves. Otherwise they keep their old target. No one abstains in this experiment.

| Visibility | What 2 and 4 see before the first update | Holdouts joining after one round | Result |
|---|---|---|---|
| Cycle 0-1-2-3-4-5-0 | Both see two votes for 0 | 2 of 2 | All five eligible people accuse 0 |
| Cycle 0-1-3-2-4-5-0 | Each sees one vote for 0 and one for another person | 0 of 2 | The whole state is fixed |
| Hidden votes | Neither sees a vote | 0 of 2 | The private vector persists |

Swap edges 1-2 and 3-4 for 1-3 and 2-4. Every degree and both contacts of 0 are unchanged. A one-time response that ignores visibility predicts no additional switches in any arm. The Lean witness proves the paired H1 outcomes. A separate regression test covers all six labeled cycles with those contacts of 0, plus the hidden-vote control. Exactly the two cycles that separate 2 and 4 recruit both. The other four leave them adjacent and split.

**Why record private choices?** Under the condition below, each person can only retain their original target or switch to 0. For any one observed round, let the direct responders be precisely those now targeting 0. Apply this response to the original assignment without social updates and it reproduces the entire snapshot. The quantifiers in `snapshot_equivalent` matter. Each time may use a different response set. It need not be possible for one direct response to reproduce a time series.

### What a later behavioral test would need

Record the disputed act, evidence available to each witness, prior alliances, status, private post-report choice, visible choices, next private choice, public accusation, withdrawal and sanction separately. Preserve abstentions in the data. Randomize visibility after collecting the private choices and compare groups. Keep evidence fixed and avoid introducing additional signals. Define the candidate victim and time window before observing the outcome.

The primary contrast is the difference between arms in the fraction of initial holdouts who newly target that person before any sanction. For the paired example H1 predicts a positive difference and the fixed direct-only model predicts zero. A visibility effect could also reflect strategic coordination, learning or deference. The direct-only control isolates one possible explanation motivated by [DeScioli and Kurzban](https://doi.org/10.1037/a0029065). O13 still awaits human source review. No human data were used. M6 retains its separate decision on which single prediction to test.

## Cascade criterion

Take a fixed finite simple undirected graph, a legal H1 assignment and a candidate victim v. A holdout is someone other than v who does not target v. A block is a nonempty set U of initial holdouts for which every member i satisfies

```
2 × number of neighbors of i outside U and different from v <= degree(i)
```

The original degree includes v when v is a neighbor. Since v cannot target itself, v cannot supply a vote for v. Even if all eligible outsiders joined, nobody in U would see a strict majority. A block prevents unanimity at v under any legal H1 start.

Call the start **quiet for v** if no rival label has a strict majority in any neighborhood. This holds after any one direct response to v from a derangement on a graph of minimum degree two. Each competing label initially occurs at most once. Quietness means H1 can add support for v but cannot lose it. Counts of competing labels cannot grow.

Under quietness, unanimity at v occurs **if and only if there is no block**. If holdouts remain and there is no block, the full remaining set violates the inequality somewhere. At least one more person joins each synchronous round. From h initial holdouts, unanimity holds by round h and thereafter.

This connects the reversible H1 model to the [resistant-subgraph criterion in Zaker, section 2, Proposition 2](https://arxiv.org/pdf/1103.1112#page=4). When excluding v as a possible supporter, keep the original majority thresholds. The Lean proof establishes the reduction directly.

**Failure outside the condition.** On the complete graph of four people, `(1,0,0,1)` alternates with `(1,0,1,0)`. Each round the only holdout joins and an accuser leaves. There is no initial block for 0 and the process never reaches unanimity at 0. This is a separate orbit from the six-person fixed-point example.

## Expulsion control

Stage 6 removes a person and clears incident accusations. Use the same pre-removal state with n live people, at most one outgoing accusation per person and h holdouts for v, counting abstainers among the holdouts.

* Removing v leaves at most h directed accusations. At unanimity it leaves zero.
* Removing any other person leaves at least n - 2 - h distinct survivors still targeting v. Each witnesses a different hostile pair.
* When `2h + 2 < n`, the first count must be strictly smaller. A random control that also allows removal of v includes ties.

These are instantaneous bounds. For E3, retain the random-removal comparison and report the immediate reduction separately. Fix a follow-up window before running. Starting from the cleared state, record time to recurrence, newly hostile survivor pairs, and which of those pairs had been hostile before expulsion. Keep the pair history even when current targets clear. Distinguish deleted pairs from surviving pairs at risk. This tests persistence beyond the mechanical reduction.

A further mechanism test would hold the departure, surviving people, cleared accusations and random draws fixed while varying whether a collective sanction was publicly observed. The current model lacks a separate response to that signal. Identical states and draws give identical outcomes until such a response is explicitly specified.

## Verification and limits

From the repository root with NetworkX installed and the pinned Lean toolchain available, run

```sh
python -m unittest discover -s eval/enumeration -p 'test_*.py' -v
(cd lean && lake exe cache get && lake build)
```

[Lean](../../lean/SackTheorem/SideTaking.lean) proves the statements about the model. [Axiom guards](../../lean/SackTheorem/SideTakingAxiomAudit.lean) cover the helper lemmas and examples as well. [The tests](../enumeration/test_side_taking.py) independently exercise the existing Python H1 function with self-targeting disabled. They also check the static deletion arithmetic for directed edges and unordered pairs.

The H1 checks cover 22,007 legal starts over one representative of every connected graph on two through five vertices. Across 109,514 start-victim pairs, 32,518 were quiet. Outside quietness there were 1,789 cases without a block that still missed unanimity. The separate removal checks cover 65,742 ordered comparisons, including abstentions. These counts describe exhaustive finite checks, with no inference about population frequencies. [M4b](tipping-point.md) extends the finite checks through six vertices and adds the H2 intervention. The behavioral test remains open.

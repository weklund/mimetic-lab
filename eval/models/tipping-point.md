# M4b · When one person changes the outcome

One change to a voting threshold turned a lasting split into unanimity in **516,618 of 10,609,514 matched comparisons**. It also destroyed a single-victim fixed point in 34,453 comparisons and changed the victim in 16,341. The same person can do all three on the same network.

These are exact counts under the [E0 design](e0-design.md), with one representative per connected graph and all labeled starting assignments. They describe the model. They do not estimate how frequently people behave this way.

Unanimity at v means everyone except v targets v. A different target is observable, but the choices cannot tell us who believes the charge, whether v accepts it, or who speaks in v’s defense. A loss compares two runs from the same start. It records no failed expulsion. A change of victim likewise compares outcomes across runs and says nothing about ritual substitution.

## Who is pivotal?

In atlas graph **G135**, person 1 sees four neighbors and person 2 sees all five others. Each row compares the same starting choices with and without lowering only person 1's threshold. A digit in position i is the initial target of person i, counting from zero.

| Start | Strict majority | Lower only person 1 | Effect |
|---|---|---|---|
| `103031` | Split fixed point | Everyone except 3 targets 3 at round two | Gain |
| `103030` | Unanimous at 0 | Alternates forever | Loss |
| `133000` | Unanimous at 3 | Unanimous at 0 | Different victim |

In the first row, person 1 is the **only** positive pivot. Person 1 sees two votes for 3, one for 1 and one for 0. With a strict majority, two of four cannot carry the vote. Under the intervention, 3 is the unique leader and person 1 switches. Person 0 now sees both neighbors targeting 3 and joins. The only blocking group was {0, 1}. Lowering person 2's threshold leaves this group intact.

Across all 15,625 starts on G135, person 1 creates 3,810 gains, compared with 3,408 for the more connected person 2. In the entire census, agents below their graph's maximum degree account for 123,327 gains. The centers of the two stars G29 and G77 have no gains and 324 and 4,680 losses respectively. Connectivity alone cannot identify a pivot. The person who switches already sees others targeting the same person. The comparison cannot tell us who made the first accusation or why.

| Size | Agent degree | Graph maximum | Placements across starts | Gains | Losses | Different victim |
|---|---|---|---:|---:|---:|---:|
| 5 | 4 | 4 | 19,456 | 4,036 | 470 | 290 |
| 6 | 4 | 4 | 1,500,000 | 229,215 | 16,028 | 6,021 |
| 6 | 4 | 5 | 593,750 | 123,327 | 4,189 | 4,164 |
| 6 | 5 | 5 | 828,125 | 160,040 | 13,766 | 5,866 |

All omitted lower degrees have zero changes. The [agent table](../enumeration/e0-agents.csv) lists all 809 graph-vertex combinations with their degrees, counts and a replayable start for every positive row. Divide gains by starts to rank within size or compare fractions across sizes. All five people in G52 tie at 324/1,024, the highest rate across the census. Among six-person graphs the highest count is 4,680/15,625. The same vertex number on different graphs denotes different agents.

A graph-start can have several positive pivots. Of 1,772,007 graph-starts, **339,279** had at least one and **207,434** had exactly one. All 516,618 gains also satisfy the stricter check that the baseline never visits any single-victim state, even transiently. These are measured results across the full finite domain, including cases outside the theorem.

## What Lean proves

[The implementation](../../lean/SackTheorem/TippingPoint.lean) lowers only the chosen person's threshold. A unique positive plurality still has to exist. Count the self label before applying the veto. Everyone updates simultaneously, without abstentions.

**Degree boundary.** A unique leader with one vote would have to own every vote. If it has two votes and the degree is at most three, it already has a strict majority. Thus lowering one person's threshold at degree zero through three preserves every round, regardless of the rest of the graph. At degree four, a difference requires 2,1,1. A tie, the self veto or an unchanged choice can still prevent a switch. `small_trajectory`, `boundary` and `Wheel.wheel_tips` prove the bound and its sharpness. On the wheel only the hub turns the fixed split into unanimity in two rounds.

**Tipping criterion for a named victim.** Fix v and the selected actor a. Start with a legal assignment. Assume no rival to v has a strict local majority anywhere (Quiet), a has at least two neighbors and each rival has at most one vote among a's neighbors (Sparse). These conditions hold after a single direct response to v from a derangement on a graph of minimum degree two, as proved in `pulse_tipping_iff`.

Under those conditions, H1 never reaches unanimity at v and lowering a makes it permanent **if and only if** both facts hold.

1. An [H1 blocking group](side-taking.md#cascade-criterion) exists. Its members initially do not target v and cannot see a strict majority for v even if all eligible outsiders join.
2. Every such group includes a and leaves a at least two neighbors outside the group other than v.

A group missing a still blocks. So does a group leaving a fewer than two eligible outsiders. Otherwise, whenever the ordinary majority rule stalls, the remaining holdouts themselves form a block. The selected actor sees at least two votes for v while each rival has at most one and switches. No current supporter leaves, so each unfinished round recruits someone. The bound is the initial number of holdouts. This is `tipping_iff` with `reaches` for the time bound.

L6 concerns one specified victim under explicit hypotheses. L7 compares eventual attractors for *any* victim with no Quiet or Sparse filter. For example, a change between two different victims is not a positive pivot in the census. The formal proof and the [independent axiom guards](../../lean/SackTheorem/TippingPointAxiomAudit.lean) establish the model claim. The finite checks exercise a separate Python implementation.

## E0 attractor counts

Each entry counts starts by the eventual period, through the first repeated state. H2 with no lowered actor agrees with H1 on every successor and shares the H1 columns. H2 with one lowered actor counts all n placements per start, including placements where the rule cannot change the outcome. The derangement table is a subset of the all-start table. No run of either rule had period greater than two in this census. That observation is bounded to n ≤ 6.

### All legal starts

| n | Graphs | H1 single | H1 split | H1 period 2 | H2 one single | H2 one split | H2 one period 2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2 | 1 | 1 | 0 | 0 | 2 | 0 | 0 |
| 3 | 2 | 14 | 2 | 0 | 42 | 6 | 0 |
| 4 | 6 | 281 | 171 | 34 | 1,124 | 684 | 136 |
| 5 | 21 | 8,679 | 12,175 | 650 | 46,961 | 56,835 | 3,724 |
| 6 | 112 | 510,239 | 1,187,461 | 52,300 | 3,540,033 | 6,603,498 | 356,469 |

### Derangements

| n | H1 single | H1 split | H1 period 2 | H2 one single | H2 one split | H2 one period 2 |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 1 | 0 | 0 | 2 | 0 | 0 |
| 3 | 2 | 2 | 0 | 6 | 6 | 0 |
| 4 | 9 | 45 | 0 | 36 | 180 | 0 |
| 5 | 44 | 880 | 0 | 220 | 4,400 | 0 |
| 6 | 265 | 29,415 | 0 | 1,590 | 176,490 | 0 |

The [JSON counts](../enumeration/e0-results.json) include every size, policy and start set. `ever` includes first hits at round zero or on cycles. `single` requires a fixed point. For instance, at n = 6 H1 reaches a single-victim state on 510,518 starts but stays there on 510,239. At n = 2 both victims qualify in the same state, counted once.

## Reproduce

Run from the repository root with Python 3.12 and NetworkX (tested with 3.7).

```sh
python -m eval.enumeration.e0 --case G135 103031
python -m eval.enumeration.e0 --case G135 103030
python -m eval.enumeration.e0 --case G135 133000
python -m eval.enumeration.e0 --case G50 10023
python -m unittest discover -s eval/enumeration -p 'test_*.py' -v
python -m eval.enumeration.e0 --write
(cd lean && lake exe cache get && lake build)
```

`--case` prints a non-official JSON replay for any atlas representative and legal start. It lists positive pivots and static certificates for each victim satisfying the hypotheses. A missing certificate means the hypotheses failed. The G50 example uses the atlas numbering, with hub 4. The Lean wheel uses hub 1. The input vector is round zero. Each run's inline `series` starts after the first update, includes the repeated state and can be read by `judge_common.load_series`. The no-low control is identical to `h1`.

The tests regenerate the full census in memory and compare both committed files. `--write` explicitly regenerates those files. Per-start paths are reconstructed on demand from the deterministic rule. The census uses no random seed, trial archive, judge verdict or change to L2.

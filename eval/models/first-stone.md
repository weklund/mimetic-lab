# M5 · The First Stone

**Under simultaneous updates, one person can break unanimity forever even if they rejoin the group at the next vote.** On a four-person clique, changing only whom that person names determines whether the original state returns in one round or the group alternates forever.

| Everyone starts at `1000` | Round zero after one edit | Round one | Round two | Outcome |
|---|---|---|---|---|
| Person 3 names 2 | `1002` | `1000` | `1000` | Original state restored |
| Person 3 names 1 | `1001` | `1010` | `1001` | Two-cycle |

Digit i is person i’s target, counting from zero. Person 0 already names 1. In the second row, person 2 now sees two votes for 1 and follows them, just as person 3 returns to 0. At the next vote their roles reverse. The original state was a fixed point. The second row reaches the competing majorities example from [M4a](side-taking.md) with a single edit.

[M5b](update-order.md) changes only the update schedule. On this clique, one-person updates lead to either victim 0 or victim 1.

## What the intervention means

[Regensburger’s discussion of Girard’s first stone](https://www.uibk.ac.at/iup/buch_pdfs/politik-des-evangeliums/10.15203-99106-107-6.pdf#page=103) asks who can act first without a precedent to imitate. The passage is on printed p. 101 (PDF page 103, notes 26 to 27). The references to Girard are via Regensburger. Our distinction between an accusation and an act of violence is a modeling choice. A first act of violence could occur after many accusations. The event studied here is the first **target choice** for a previously unnamed person.

Use [E0](e0-design.md) on a fixed finite simple undirected graph. Each person must target someone else. All update simultaneously. H1 copies a strict local majority. The M4b variant lets one designated person follow a unique positive plurality. Both count every label before applying the self veto. A tie, insufficient support or a winning self label leaves the old target in place.

Here we change one **choice** once, before the first update. Everyone, including the person who changed, then follows the chosen rule. Compare with the unedited start on the same graph. [M4b](tipping-point.md) changed a **threshold** for the entire run.

| Role | Intervention | Question |
|---|---|---|
| Initiator (L8) | Name v when nobody targets v | Who else can ever follow? |
| Accelerator (L6) | Lower one threshold | Which existing blocks can the actor open? |
| Dissenter (L9) | Switch from v to a rival r once | Can that prevent unanimity or undo it? |

Unanimity at v means every person except v targets v. A withdrawal redirects a vote and says nothing about the victim’s assent, a belief in guilt or an active defense of the accused. Initiation is supplied externally. We do not infer who volunteers, why, or whether anyone escalates to violence.

In the Gospel discussion in David Cayley’s *The Scapegoat* (CBC Ideas, 2001), Girard describes a minority that challenges the judgment after the Resurrection and risks becoming a target itself. L9 instead asks about a one-person change of target before or at unanimity. There is no mechanism for a crowd to retaliate against dissenters. The legal-domain corollaries `legal_initiation` and `legal_repair` make the actor and target restrictions explicit while retaining the more general lemmas.

## L8 · The limit of a single seed

**Copying cannot invent a target.** If nobody names v initially, nobody ever will under either policy. If a alone introduces v, the only possible followers are leaves whose sole neighbor is a. This bound holds at every round, for any choice of the person with the lower threshold.

The reason is local. Nobody except a sees those leaves. A person outside that set can therefore see at most one vote for v. With two or more neighbors, that single vote cannot be a unique leader. With one neighbor, copying v would require being one of a’s leaves already. In particular, when everyone has at least two neighbors, a lone seed recruits nobody.

Call a start **Quiet at v** if no rival of v has a strict majority in any neighborhood. Under H1, if the edited start is Quiet, unanimity at v occurs **if and only if** every person other than a and v is a leaf attached to a. In that case a keeps targeting v, every eligible leaf follows in one round and unanimity persists.

On the star centered at 1 with leaves 0, 2 and 3, change person 1’s target to 0.

| Before | Edited | Round one | Round two | Reason |
|---|---|---|---|---|
| `1232` | `1032` | `1000` | `1000` | Quiet. The center stays. |
| `2212` | `2012` | `2200` | `2002` | The center sees a majority for 2. The last two states alternate. |

The second row shows why the shape alone does not suffice. Quiet is unnecessary for the bound on who can ever join.

## L9 · A withdrawal before unanimity

Assume H1 reaches unanimity at v without the edit and the edited start is Quiet at v. Then a single supporter d prevents unanimity at v forever **if and only if** the original state contains a group U with both properties below.

1. U excludes v, contains d, and d is its only member targeting v.
2. For every member of U, at most half its neighbors are outside U and different from v. Count v in the degree even though v cannot target itself.

After the edit, U is a [blocking group](side-taking.md). Conversely, Quiet lets us deduce a block from failure. Every such block must include d because a block excluding d would also have stopped the original run.

On the six-cycle in numerical order, `103000` reaches `100000` in one round. If person 3 switches to 4, the edited start `103400` is fixed. People 2 and 3 each see only one possible outside vote for 0. Together they block. Neither can block alone.

## L9 · A withdrawal from established unanimity

Start at unanimity at v and let d switch to r. H1 applies throughout. Quiet is unnecessary here.

- **At minimum degree three**, d immediately rejoins. Only v can supply a contrary vote among d’s neighbors. The entire original state returns in one round unless v also names r and v and d have a common neighbor with exactly three neighbors who is different from r. This is an equivalence. The exception for r implements the self veto.
- **At minimum degree four**, exact recovery in one round is guaranteed. Two rival votes can at most tie at degree four. The restored state is fixed by [L1](side-taking.md).
- **For permanent loss**, one sufficient condition is a triangle consisting of v, d and a third person i. Both d and i have degree three, both differ from r, and v targets r. Then v keeps naming r and at least one of d and i names r at every round. The clique above witnesses sharpness. The triangle result leaves other degrees unrestricted.

**Delayed recovery is possible.** Put a hub at 4 and connect the rim in the order 0, 1, 2, 3, 0. Start at `10000`. If person 2 switches to 1, the trajectory is `10100` → `10010` → `10000`. Person 3 follows the pair but person 2 is across the rim from 0. This time unanimity returns in round two.

Every loss here concerns the named v. A different victim, a split and a cycle are distinct outcomes.

## Verification

The [Lean development](../../lean/SackTheorem/FirstStone.lean) uses the existing H1 and M4b transitions. Its [audit](../../lean/SackTheorem/FirstStoneAxiomAudit.lean) guards every theorem. The [claim map](../../claims/claims.yaml) records the pass criteria and limitations. Only L8 and L9 change status. G4, the stochastic L2 conjecture and the Black verdicts are unchanged.

| Result | Lean declaration |
|---|---|
| Absence and propagation under both policies | `no_invention`, `first_stone` |
| Quiet H1 equivalence and time bound | `first_stone_iff`, `first_stone_persists`, `Witness.center_initiates` |
| Blocking criterion for withdrawal | `withdrawal_iff` |
| Rejoining and exact one-step recovery | `rejoins`, `rival_iff`, `repair_iff`, `repair_four` |
| Permanent loss and sharpness | `triangle_loss`, `Witness.three_is_sharp` |

The [Python tests](../enumeration/test_first_stone.py) check connected atlas representatives. They exercise propagation on all legal starts of sizes 3 to 5, the Quiet withdrawal criterion on sizes 3 to 4, and all legal withdrawals from unanimity at minimum degree at least three through size six. They also replay the examples above. These are independent finite checks of the implementation. The proofs do not certify the Python code.

```sh
python -m unittest eval.enumeration.test_first_stone -v
(cd lean && lake exe cache get && lake build)
```

# M5b · Does dissent survive update order?

**One withdrawal on the same five-person tree can restore the original victim, select another victim or leave a lasting split.** Only the order of updates changes. Across 66,454 withdrawals, 6,146 allowed more than one victim outcome under fair sequential updating. Of those, 233 allowed all three categories.

## A five-person example

In atlas graph G30, 3 sees 1, 2 and 4. Person 4 also sees 0. These four edges are undirected. Start at `10000`, a fixed point where everyone except 0 targets 0. Each digit gives one person's target in index order starting at zero. Person 3 redirects to 1 once, giving `10010`. Everyone then follows H1.

| First sweep, repeated until fixed | First changes | Final state | Victim | Orders out of 120 giving this state |
|---|---|---|---|---:|
| 0, 1, 2, 3, 4 | 2 joins 1, then 3 returns to 0. On the next sweep 2 returns too. | `10000` | 0 | 60 |
| 0, 1, 2, 4, 3 | 2 and 4 join 1 before 3 reconsiders. | `10111` | 1 | 40 |
| 0, 1, 4, 3, 2 | 4 joins 1. After 3 returns to 0, person 4 sees a tie. | `10001` | Split | 20 |

Under simultaneous updates the same start leads to the cycle `10101` ↔ `10011`. The [M5 four-clique](first-stone.md) also cycles under simultaneous updates. Its 24 repeated orders divide evenly between victims 0 and 1. On the five-wheel with hub 4, 100 orders restore 0 and 20 select 1. The wheel recovers at 0 under simultaneous updates.

## What Lean proves

The [proofs](../../lean/SackTheorem/UpdateOrder.lean) use the existing `SideTaking.localStep`. One actor counts all current neighbor targets, copies a strict majority, and keeps their previous choice if no majority exists or the winner is themselves. A **fair** schedule activates every person infinitely often. A repeating permutation is fair. Fairness also allows varying orders, repeated actors and arbitrarily long finite delays.

### L10 · Convergence

Count the edges whose endpoints name different people. If a vote changes, the actor gains more agreeing neighbors than they lose. No other edges change. `discord_drop` counts both directions and divides by two. `change_bound` bounds the number of actual changes in **every prefix** by the initial disagreement count. A single change can remove just one disagreeing edge. The directed sum counts that edge twice. Time spent on idle votes is unrestricted.

Every sequential run eventually stops changing (`settles`). Under fairness the final state must be an H1 fixed point (`fair_fixed`). A schedule that ignores an eligible actor can stop changing before reaching a fixed point. A fixed point may still be split.

### L11 · Victim selection

`Clique.two_victims` starts at the same legal withdrawal as M5. Activating 3 first restores 0, while activating 2 first selects 1. Both schedules then visit all actors cyclically. After finding G30 in the census, we also proved `Fork.three_outcomes`. The Lean witnesses certify reachable outcomes under fair schedules. The permutation counts come from Python.

### L12 · An exact test for a specified victim

`robust_iff` proves that the following test accepts exactly when **every** fair schedule ends with all people except v targeting v.

1. At a fixed point, check unanimity at v. A split or a different victim fails.
2. Otherwise branch on each actor whose vote would change. Require all branches to pass.
3. Start with the disagreement count as a depth bound. Decrement it on each change. L10 ensures the search cannot run out of depth before reaching a fixed point.

Idle turns can be deleted. Conversely, every finite path to a fixed point can be continued by a fair cycle. This is why the test handles even nonperiodic schedules. It tests a named victim, allowing different final choices by that victim. Searching every branch can be expensive. The Python version caches reachable terminal states.

There is also a static test. When no rival of v starts with a strict majority in any neighborhood (`Quiet`), `quiet_order_iff` says that **each** fair order reaches permanent unanimity at v exactly when the [M4a blocking group](side-taking.md#cascade-criterion) is absent. The same group test works for simultaneous H1 under Quiet. The unrestricted search does not assume Quiet.

## What this means for G4

The split on G30 persists forever. Starting from the withdrawal, the path `10010` → `10011` → `10001` never reaches unanimity. Strict local majority alone therefore falls short of the inevitability described in [G4](../../claims/claims.yaml). H1 omits the multiplying attraction in that claim. The lab supplies the schedule. Sensitivity to timing cannot establish that Girard attributed victim selection to update order or regarded the victim as arbitrary.

Quiet does not guarantee unanimity. On a triangle at `120` every actor sees a tie. The state is Quiet at 0 and the group stays split under every order.

## Census

The [design](update-order-design.md) fixed the domain and pass criteria before the sweep. The clique and wheel pilots were already known. On each connected graph representative, enumerate every stable unanimous baseline and every legal one-person withdrawal. With at least three vertices a unanimous state has a unique victim. Count each intervention separately, even if two create the same edited vector.

| People | Graphs | Withdrawals | Simultaneous original | Different | Split | Cycle | Multiple outcomes under fair orders |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 2 | 20 | 4 | 10 | 6 | 0 | 0 |
| 4 | 6 | 378 | 194 | 18 | 110 | 56 | 90 |
| 5 | 21 | 4,536 | 3,351 | 66 | 890 | 229 | 601 |
| 6 | 112 | 61,520 | 52,058 | 178 | 7,414 | 1,870 | 5,455 |
| Total | 141 | 66,454 | 55,607 | 272 | 8,420 | 2,155 | 6,146 |

| Possible outcomes under all fair sequential schedules | Withdrawals |
|---|---:|
| Original only | 52,632 |
| Different only | 34 |
| Split only | 7,642 |
| Original or different | 1,422 |
| Original or split | 4,491 |
| Original, different or split | 233 |

For 7,048 withdrawals multiple final vectors were possible. In 6,146 the victim identity or presence of a split also varied. The implementation compares actual victim IDs before grouping them for this table.

Over **44,847,912** withdrawal and permutation pairs, 37,946,036 restored the original victim, 428,494 selected a different victim and 6,473,382 ended split. Each edit contributes n! orders. In this finite census, repeated permutations reached every terminal vector found by the unrestricted fair search. We have no general proof that repeated permutations suffice. The counts give neither probabilities on arbitrary schedules nor estimates of human behavior.

## Reproduce

From the repository root with NetworkX installed, the case arguments are atlas ID, original victim, that victim’s target, withdrawing actor and new target. Each terminal state has an effective prefix listing the actors whose targets change. Follow the prefix with any fair schedule.

```sh
python -m eval.enumeration.update_order --case G30 0 1 3 1
python -m eval.enumeration.update_order --case G18 0 1 3 1
python -m eval.enumeration.update_order --case G50 0 1 2 1
python -m eval.enumeration.update_order --write
python -m unittest eval.enumeration.test_update_order -v
(cd lean && lake exe cache get && lake build)
```

The [tests](../enumeration/test_update_order.py) regenerate the [results](../enumeration/update-order-results.json), verify domain size using the independent leaf criterion, and compare every legal start on three- and four-person representatives with direct one-person updates. The [axiom audit](../../lean/SackTheorem/UpdateOrderAxiomAudit.lean) also runs the Lean decision test on accepting and rejecting inputs. Python and Lean are checked separately.

The model observes target choices. It assigns no beliefs, motives or retaliation against dissenters. These are results about the schedule assumption for H1. G4, the stochastic L2 conjecture and all contract verdicts keep their existing status.

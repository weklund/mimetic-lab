# M5b · Schedule audit design

Hold the graph, initial choices, withdrawal and H1 rule fixed. Only the update schedule varies. Each actor sees current votes, including votes for self. A strict majority changes the actor's choice unless it names that actor. Everyone has one non-self target. No abstentions, removals, persistent interventions, H2 thresholds or random tie breaking.

## Pass criteria

- L10 requires a Lean bound on effective changes by the initial number of disagreeing edges, eventual constancy with any sequential schedule, and a fixed point under fairness. Nobody promises a bound on idle turns.
- L11 requires a legal single withdrawal from a fixed point, with two fair schedules selecting different permanent victims in Lean.
- L12 requires a finite criterion proved necessary and sufficient for every fair schedule to settle at a specified victim v. A split must fail that test. Comparing all permutations alone would leave the question open.
- Guard each new theorem's axioms in the default build. Publish the census even if the previous pilot fails to reproduce or the schedules always agree elsewhere.

## Census unit

Use one representative of each connected simple undirected graph in the NetworkX atlas with 3 to 6 vertices. Two vertices cannot supply a legal third target. For each v, assign every other person to v and vary v's target over all legal choices. Keep only H1 fixed points. For every d other than v, redirect d once to each r other than d and v. Count each (graph, v, original target of v, d, r) once, even when two edits yield the same vector. The edited vector is time zero.

1. Synchronous H1 updates all actors from the same state. Follow the orbit to a fixed point or first repetition.
2. For every permutation of the vertices, visit each actor in order, immediately incorporating changes. Repeat that same permutation until fixed. Count order outcomes and also collect the distinct outcomes per edit.
3. For unrestricted fair schedules, explore every possible one-actor change from every reachable state. Ignore idle steps. Memoize the reachable fixed points. Check strict decrease of disagreeing edges on every change. Each finite path can be followed by a fair tail. Record possibilities only, with no distribution on infinite schedules.

Classify fixed points as original victim, different victim (keep identity), or split. A simultaneous cycle has its own category. For each edit compare the sets of possible final victims, treating split as a separate possibility. Report whether repeated permutations miss any fair outcome. Preserve the distinction between different fixed vectors and different victim outcomes.

## Known pilots

Before this design, the four-clique at 1001 alternated synchronously and split 12/12 between victims 0 and 1 over repeated permutations. The five-wheel at 10100 (hub 4) recovered synchronously and split 100/20 between 0 and 1. These are regression examples. The census describes this finite domain only.

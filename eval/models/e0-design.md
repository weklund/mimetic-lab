# M4b · E0 design

Frozen before the full sweep. The five-person pilot and the M4a checks were already known. L6 and L7 in the [claim map](../../claims/claims.yaml) record the tests and failure conditions. This is a deterministic stage 4b experiment. No seed, stochastic stage, expulsion or empirical dataset is involved.

## Census

Use one labeled NetworkX graph atlas representative for every connected simple graph of size 2 through 6. The singleton has zero legal fully assigned starts. On each graph enumerate all `(n-1)^n` assignments with no self target. Report derangements (distinct targets) again as a subset. Count starts, including those already at an attractor. Do not weight by the number of graph labelings.

Update all people simultaneously, counting all votes before the self veto. A tie, a winner equal to oneself or an unmet threshold preserves the previous target. H1 requires strictly more than half. For deterministic H2 the ordinary requirement is `floor(k/2)+1` votes, which matches H1 exactly. Run the no-low control and each of the n possible choices of one fixed agent whose requirement becomes one vote (threshold 1/k). Keep the unique plurality condition. Include even placements that leave the rule unchanged. No other thresholds are sampled.

Follow the finite state map to first repetition. Count single-victim fixed points, other fixed points, period two and longer periods separately. A victim v is targeted by everyone except v. For n = 2 both people qualify, counted as one start. Count ever reaching such a state from round zero separately from the eventual attractor. Check L1 T1 on all single-victim starts under H1 and T2 on every derangement under both rules.

## Paired intervention and wheel

Match on graph and starting targets. A positive pivot changes a nonsingle attractor to a single-victim fixed point. Record losses, changes between victims, and positive pivots for which H1 never even visits unanimity. Keep placements and distinct graph-start pairs separate. Count how many positive pivots each start has and compare by degree and maximum-degree status. Rank vertices by the fraction of legal starts they tip on their own graph. These are model agents. Atlas identifiers have no meaning across graphs.

In the pilot the rim is 0-2-3-4-0 with hub 1. Start at (1,2,3,0,0). Only lowering 1 should take the split to unanimity at 0, within two rounds. A unique plurality short of majority first becomes possible at four votes with counts 2,1,1.

## Theorem scope

Fix a candidate victim v. Use the [M4a block](side-taking.md#cascade-criterion) with the original degrees. Under Quiet and local sparsity at the selected person a (L6), every existing H1 block must contain a and leave it at least two neighbors outside the block other than v for the lower requirement to break the impasse. Test necessity and sufficiency in Lean. Separately prove the degree bound without those assumptions. The full E0 table includes competing majorities and is wider than the equivalence.

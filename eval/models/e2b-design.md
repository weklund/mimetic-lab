# E2b · The Speed of the Snowball

## What would count as evidence?

[E2](e2.md) saw a shorter wait for unanimity with squared weights at N = 20. That observation informed this design. E2's seeds and near-unanimity stopping rule are excluded here. L13 asks whether squaring the weights brings exact unanimity forward. L14 asks whether it makes support for the same person grow at an increasing rate within a run. Either claim can fail independently. No trial, pilot or parameter search on this grid precedes registration.

## Fixed comparison

Use Python 3.12 with [E2's pinned packages](../e2/requirements.txt) and [synchronous E2](e2-design.md). Use N = 20 and 40 to test the earlier timing contrast and its extension to a larger group. Use **100 new seeds, 1000 through 1099**, at each size, across eight arms (1,600 runs). All trials start without targets. For each size and seed, use the same graph, holders, models, initial desires and indexed draws across arms, except for the specified holder intervention below.

- Generate the connected Watts-Strogatz graph with k = 6, p = 0.15 and seed ID in NetworkX. Use E2's PCG64 streams from [N, seed], M = N/2 objects, prestige = followers plus the holding bonus, mu = 0.10, beta = 1, eta = 0.10, tau = 1, lambda = 0.50, decay = 0.02. SELF and recognition are off.
- Preserve the nine E2 draws per actor per round, the old-state snapshot for all neighbors and the actor's provisional vote before H3. Observe after decay. Always simulate **600 rounds** with no deletion, even after the first trigger or exact hit. Neither a large minority nor a 38/39 vote ends observation.
- Possession permits rivalry when a person wants someone else's object and the prestige gap is at most one. Shared desire **also requires that the holder wants that same object at the start of this round**, before either can copy a desire. This gates both directions of the rivalry proposal. Keep all other mechanisms fixed. The holder need not be the person's model. Shared desire can occur by chance.

| Arm prefix | Rivalry | Desire copying (alpha) | Initial desires | Gamma | Use |
|---|---|---:|---|---|---|
| possession | Possession | 0.15 | Ordinary | 1, 2 | L13 and L14 |
| shared | Shared desire | 0.15 | Ordinary | 1, 2 | L13 and L14 |
| fixed | Shared desire | 0 | Ordinary | 1, 2 | Descriptive |
| delayed | Shared desire | 0.15 | No holder wants own object | 2 | Descriptive |
| blocked | Shared desire | 0 | No holder wants own object | 2 | Negative control |

For delayed and blocked, replace **every** holder's initial desire by a uniform object other than their own. In object ID order take M independent integers in [0, M - 2] from E2's unused third stream, skipping the held object in the mapping. Non-holders keep their draws. This matched control removes all initial shared conflicts. Delayed can acquire them only through copying. Blocked must remain empty. In fixed, a run with no initial shared conflict must also remain empty. These controls separate an opportunity for rivalry from its activation.

## L13 · First exact unanimity

Let T be the first round when every person except one named v targets v. The victim's own target is free. Abstentions count against unanimity. Record a miss as null. For each run use **W = T - 1** completed rounds spent waiting, or 600 for a miss. Thus a hit at round 600 beats a miss. Compare all 100 pairs in each size and rivalry rule, including double misses as ties. Report hit counts, unconditional mean W, paired wins, ties and losses. Conditional hit medians are descriptive only.

Require a reduction of **at least 20%** in mean W under gamma 2 relative to gamma 1 (a positive linear mean and 5 times the squared sum no greater than 4 times the linear sum), plus the paired evidence threshold below. One fifth sets a material effect well below E2's exploratory contrast.

## L14 · Within-run acceleration

Find the first post-decay round a when one target receives at least 20% of the N - 1 possible votes (4 at 20, 8 at 40). Pick the largest count then lowest target ID on ties. Lock that person, even if another later leads or wins. Let C(t) be the count targeting that person at round t.

1. First gain = C(a + 2) - C(a).
2. Second gain = C(a + 4) - C(a + 2).
3. Count acceleration only when **second gain > first gain > 0**. For example 4, 6, 9 qualifies. 4, 6, 8 and 4, 3, 8 do not.

This measures increasing net recruitment over equal short windows early in a cascade. It allows room below the ceiling and avoids choosing the eventual winner in hindsight. A jump straight to unanimity need not qualify. No crossing, a crossing after round 596 or a lost lead without the required gains gives no success. Retain all 100 runs in each denominator. Publish window availability separately. This is one local definition, sensitive to overshoot and the window length.

Require **at least 10 extra accelerating runs out of 100** with gamma 2 relative to gamma 1, plus the paired evidence threshold. Ten percentage points is the lab's minimum material difference. A win means only the squared run accelerates. A loss means only the linear one does.

## Decisions and safeguards

For each claim, score four comparisons (two sizes by two rivalry rules). For L13 a win means a shorter W under squaring. For both claims exclude ties only from the sign calculation. With w wins and l losses, use the one-sided exact fair-sign tail from w through w + l in a Binomial(w + l, 1/2), or 1 if all tied. Require **p <= 0.05 / 8 = 1/160** in each comparison, a Bonferroni bound across all eight. This tests a direction under independent, equally likely signs among discordant simulation pairs. The effect cutoffs are separate descriptive requirements. No inference to human populations.

A claim passes only if **all four** comparisons meet both requirements. Record it as reproduced on this grid after deterministic replay, otherwise refuted on this grid. Preserve L2 and every G claim. No averaging across sizes, substitute seeds, retuning or alternate windows. Missing, duplicated, illegal or incomplete records, a violated negative control or a failed replay invalidate scoring and require correction before interpretation.

Archive the target histories and seeds, publish per-run metrics and summaries and reproduce each record from its inputs. Report first hostility, exact hits, activation under the extra controls and both registered comparisons. All additional breakdowns are descriptive. The experiment measures a first event and local changes in support. It says nothing about permanence, guilt, recognition or peace after expulsion.

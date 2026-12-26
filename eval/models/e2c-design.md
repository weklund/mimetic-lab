# E2c · The Search for a Victim

## Design and scope

[E2b's exploratory follow-up](e2b.md#who-drew-the-votes-an-exploratory-follow-up) found 231 early mismatches and 219 later changes of unanimous target among 700 hits. Pooling exponents and giving early hits longer follow-up precluded a clean comparison. Those observations informed these hypotheses. This protocol precedes any pilot or trial on the new grid. Keep the E2b data separate.

Three questions have different endpoints. Can an early vote leader predict the first unanimous target (L15)? What breaks uninterrupted unanimity (L16)? Does a different person later receive unanimous votes (L17)? A return to the original target after an interruption differs from continuous agreement and from a change of target. No one is removed.

## Fixed grid and clocks

Use Python 3.12, [E2's pinned dependencies](../e2/requirements.txt) and the [E2b transition](e2b-design.md#fixed-comparison) without delayed or fixed-desire arms. Use N = 20 and 40, **fresh seed IDs 2000 through 2199** at each size, four arms per seed. This gives 1,600 ordinary histories, with 200 pairs per size and contrast before eligibility.

- Use the E2 initial state, connected Watts-Strogatz k = 6 and p = 0.15 seeded by ID, PCG64 streams from [N, seed], N/2 objects, distinct holders and no initial targets. Within each size and seed, reuse the graph, assignments and nine indexed uniforms per actor per round in every arm.
- Cross possession and shared-desire rivalry with linear and squared copying (gamma 1 and 2). Use synchronous H3, old-state proposals, mu = 0.10, beta = 1, alpha = 0.15, eta = 0.10, tau = 1, lambda = 0.50 and decay = 0.02. SELF and recognition are off. Shared desire requires the holder also to want that object before copying. No requirement that the holder be the model.
- Record **700** post-decay rounds per history. Only rounds 1 through 600 qualify a first hit T. Require every person except v to target v. The victim's vote is free. Abstentions count against unanimity. A miss stays a miss even if the first exact hit occurs in round 601. For each hit follow exactly the next 100 rounds through T + 100, including when T = 600. Ignore later rounds for all endpoints.
- At the first nonempty round and at the first round with at least one fifth of the N - 1 possible votes for one person (4 or 8), record the most targeted person. Break ties by lowest ID. A forecast must precede T strictly. A simultaneous first crossing and hit gives no forecast. The target at T is the first unanimous target, with no presumption of eventual permanence.

## L15 · Early selection

At each size and exponent compare shared desire against possession. Pair only seeds with a hit and a strictly earlier one-fifth forecast in **both** arms. Each arm predicts its own first unanimous target using its own locked early leader. A win means shared desire alone predicted correctly. A loss means possession alone did. Require **at least 15 percentage points** higher accuracy with shared desire and the directional test below in each of four comparisons.

Report separately per arm the first nonempty leader's accuracy, early leader accuracy, tied leaders, same-round exclusions, misses and matches per 200 starts. A no-forecast or miss is no success for that last yield. The conditional contrast concerns paired opportunities. It is sensitive to selection into this subset. Report both denominators and keep the first nonempty forecast descriptive.

## L16 · Uninterrupted unanimity

For each ordinary hit, branch from the complete post-decay state at T. For the next five rounds only, replay the same random draws with **decay disabled** in the branch. All other mechanisms continue, including rivalry. Do not feed the branch back into the original history. Count a success only if every round T + 1 through T + 5 has exact unanimity for the original v. A gap followed by recovery fails.

Pair the two continuations within each hit, separately in each of the eight cells. A win means only the branch without decay keeps unanimity. A loss means only the ordinary trajectory does. Require an increase of **at least 20 percentage points** without decay and the directional test below in every cell. This isolates the effect of continuing decay after selection. It leaves open losses due to new rivalry or changes of vote.

Report uninterrupted survival for 1, 5, 20 and 100 further ordinary rounds and for five rounds without decay. Five rounds allows repeated decay opportunities before the longer identity check. Under ordinary independent decay, surviving k further rounds requires all k(N - 1) non-victim clearing draws to spare the vote. Thus 0.98 raised to k(N - 1) is an upper bound on the probability, with other mechanisms potentially lowering it. This is a population bound, not a cutoff on a finite sample.

## L17 · Replacement

For each size and rivalry rule pair seeds that hit by round 600 under both exponents. Each arm follows its own first unanimous target for exactly 100 further rounds under ordinary decay. Mark replacement if **any** of those rounds is exactly unanimous for a different person, even if the original person later returns. Mark at most one replacement per run. A win means replacement under linear copying alone. A loss means replacement under squared copying alone. Require **at least 10 percentage points** fewer replacements under squared copying and the directional test below in every one of four comparisons.

Report descriptive counts for each cell of a first break in unanimity, a subsequent return to exact unanimity for the original person after that break, and a different unanimous target. Return and replacement may overlap. Record how often the original person is the unanimous target at T + 100 and how often there is no further exact hit of any kind. No replacement can simply mean no later unanimity. Compare rivalry rules descriptively within exponent as well.

## Decisions and safeguards

Use paired binary outcomes. A tie means both succeed or both fail. Include ties in each paired rate and rate difference. If m pairs are eligible and w and l are the wins and losses, require 100(w - l) >= margin times m. The margins 15, 20 and 10 are lab choices for material differences in forecast accuracy, continuity and replacement respectively.

Use the one-sided exact sign tail from w through w + l in Binomial(w + l, 1/2), with all ties giving p = 1. Require **p <= 0.05 / 16 = 1/320** per comparison, a Bonferroni bound across 4 + 8 + 4 directional tests. This tests direction conditional on discordance under independent fair signs. The margin is a separate requirement. No pooling. The matched-hit comparisons condition on outcomes under both rules and do not estimate unconditional causal effects.

Require at least **40 eligible pairs** per comparison. If any comparison for a claim has fewer, leave that claim stated and mark it inconclusive. Otherwise mark the claim reproduced on this grid only if every comparison meets both tests, and refuted on this grid if any fails. No replacement seeds, new cutoffs or alternative windows. Replay must match every history and branch. Illegal, duplicate, incomplete or inconsistent records invalidate the run until corrected.

Publish full vote histories, input assignments, branch votes, a per-run table, cell summaries, matched counts, effect sizes and all tests. Record both positive and negative results. Any further analysis is exploratory. Prior claims and the Black contract stay unchanged. No test scores guilt, the transmission of belief, the consequences of expulsion, or a claim about people.

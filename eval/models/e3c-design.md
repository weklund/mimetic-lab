# E3c · Who Becomes the Next Target?

## A redirection experiment

The [E3b identity audit](e3b.md#exploratory-target-identity-analysis) found that identical agreement rates can hide different first unanimous targets. Its competing target w arose through the history of the group. In E3c assign two alternative targets independently of that history, conditional on the eligible IDs. Hold the accuser, population and subsequent random draws fixed. Does the crowd follow a redirected accusation? Does the effect persist for candidates on both sides of a difference in prestige, network degree or past exposure to hostility?

This registration precedes all E3c pilots, simulations and scoring. The E3b analysis motivated the hypotheses. Its trials are excluded.

## Grid and entry

Use Python 3.12 and [pinned dependencies](../e2/requirements.txt). Use the [E3b initial conditions and entry rule](e3b-design.md#starts-and-eligibility) at **N = 40** with **fresh seed IDs 5000 through 6199** inclusive. Cross possession and shared-desire rivalry with linear and squared H3. Four cells of 1,200 starts, 4,800 total. Apply the ordinary synchronous E2 transition, no initial targets, mu .10, beta 1, alpha .15, eta .10, tau 1, mediation .50, decay .02, recognition and self votes off. Reuse graph, initial holdings, desires, models and indexed draws across rules within seed.

At the first post-decay round T from 1 through 600 with at least 38 of 39 possible non-self votes for v, stop entry. Record exactly one classification per start. Miss by 600, exact entry (39), abstention (38 and the other non-target abstains) and competing accusation (38 and h names another survivor w) exhaust the cases. The vote of v is free. **Only competing accusations qualify.** Never wait for a later event, force entry or replace a seed. Keep ineligible starts in coverage only.

## Candidates and intervention

1. Remove v once using [E3 deletion and repair](e3-design.md#interventions-at-t). Use the same third PCG64 stream, consuming the unused deletion index before the T repairs. Leave original IDs in place. Work with this common state of 39 living people.
2. Exclude v, h and w. From the remaining 37 IDs in ascending order, draw the ordered pair **a, b** uniformly without replacement. Use NumPy Generator with PCG64 on child index 3 of a fresh SeedSequence([40, seed]).spawn(4), choice of size 2 without replacement. The dedicated fourth stream leaves the first three untouched. No selection for past prominence, adjacency, degree or desired outcome.
3. Fork four branches from the same repaired state. Give h a vote for a (**name_a**), b (**name_b**), the original w (**original**) or nobody (**erase**). All other ballots are empty. Reuse the original update stream with one full 40 by 9 draw matrix indexed by original ID in each round. No change to who can be targeted and no requirement of adjacency. Only this initial ballot differs. No forced persistence, further editing or removal. Observe +1 through +100 after T for every eligible start. Exclude +0.
4. Before any follow-up record for both candidates **prestige** (living followers plus one for holding an object after repair), **degree** (living neighbors after removal), and **prior votes** (total incoming accusations over rounds 1 through T minus 1, counting repeated votes). Prior votes are measured before the trigger. These are pre-intervention characteristics, not assigned treatments.

## Outcomes

For each branch record the first round and target of **exact agreement** (all 38 other survivors name one person) and of **concentration** (at least 31 of those 38). The target's own vote is free. Record missing events separately. Concentration can precede exact agreement on somebody else. The primary outcome is the first exact target within 100 updates. A miss supplies no identity. There is no second expulsion.

Let A and B be the first exact targets in name_a and name_b, respectively, using a distinct missing value. In each eligible seed compute the paired gain for a as I(A = a) minus I(B = a), and the gain for b as I(B = b) minus I(A = b). A missing identity makes each equality false. Each candidate thus serves as its own control. Each contrast below uses **one observation per eligible seed per cell**, never two independent samples for a and b.

- **L25 · Naming advantage.** Average the two gains within seed. Require at least **20 percentage points** on average in each of four cells, including one-sided and double misses. Positive and negative seed averages are wins and losses. A zero average is a tie.
- **L26 · Both targets follow the vote.** Restrict to starts with exact agreement in both redirected branches. Require a **strict majority** of these pairs to have A = a and B = b together in each cell. This is a stronger identity test than a mere change of target. Treat every other paired hit, including an unchanged identity, as a loss. Use the one-sided fair binomial tail on all paired hits. Report the conditioning explicitly.
- **L27 · Prestige**, **L28 · Degree** and **L29 · Prior hostility** each use one attribute above. Keep pairs with unequal values on that attribute, excluding only that attribute's ties. For each cell separately test the gain for the lower candidate and the gain for the higher candidate. Each must average **at least ten percentage points** and clear the sign test. Include misses as in L25. A pass establishes a naming effect in both ranks. It cannot establish equal effects, isolate the causal role of the attribute or control the three attributes jointly.

The 20-point margin asks for a gain of one selection per five opportunities. Ten points requires at least half that gain on each side of an attribute difference. The majority test asks whether two successful redirections are typical among paired hits. These are lab criteria chosen before scoring.

## Decisions and reporting

Four L25, four L26 and eight each for L27 through L29 give **32** decisions. For each require the stated effect threshold and a one-sided exact fair sign tail **p <= 1/640** (0.05 divided by 32). Include ties in mean gains, exclude them from the sign tail. Sum fair binomial probabilities from the observed wins through all non-ties. All ties give p = 1. L26 uses its full binary denominator. Use exact integer comparisons at the boundaries. A required comparison with fewer than 40 observations before dropping sign ties leaves its claim stated and inconclusive. Otherwise every required comparison must pass for reproduced. Any failure means refuted on this grid. No pooling, retuning or optional stopping.

Publish coverage, attribute ties, effects, denominators, wins, ties, losses and all 32 decisions. For each rule give the numbers with both, only A, only B and neither exact hit. On paired hits distinguish both following, reversed assignment, same identity and all other switches. Descriptively report first concentration and first exact target counts by a, b, w, h, another survivor or none in all four branches. Neither the controls nor concentration can substitute for an exact decision.

Archive initial inputs, entry ballots, trigger and repaired state for eligible starts, candidate identities, attributes and all branch ballots. Verify the ledger and decisions from the archive and replay all starts. Results concern public votes conditional on a single residual accusation. Target identity does not establish guilt, innocence, victim assent, a completed sanction, dissent, or reconciliation. No G claim or contract verdict changes.

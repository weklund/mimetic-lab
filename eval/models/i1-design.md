# I1 · The Observational Equivalence Theorem · Verification plan

[Milestone 35](https://github.com/weklund/mimetic-lab/milestone/35) · [Identification #68](https://github.com/weklund/mimetic-lab/issues/68) · [Claim map](../../claims/claims.yaml)

**Chronology.** This is a proof and verification plan. A pilot already examined all schedules through six voters, endpoint paths through twelve and the three-person example. Work on the Lean proof began locally before this plan. These checks reproduce and extend that exploration. There are no fresh statistical predictions or simulated human trials here.

## Question and observable

[L4](side-taking.md#paired-visibility-test) allows a different set of direct responders at each snapshot. Here we ask for one law fixed before observing any votes that reproduces the probability of every complete ordered path. Fix the voter names, clock and visibility schedule. A name at each position is known. Nothing about private judgments, tickets or motives is observed. With random assignment we explicitly average over assignments and compare by position. If these marginals differ, the richer logs differ too.

A group of at least two people votes sequentially, once each, for one of two external targets. No blanks or changes. An earlier position is either shown or hidden at each subsequent turn. This directed schedule is fixed before any votes. All histories have positive probability under copying.

- **Copying** draws uniformly and afresh from one ticket for each target and one ticket for each visible earlier ballot. A ballot ticket repeats its target.
- **Shared judgment** draws one propensity in [0,1] per group, then each person independently votes for the first target with that probability. Any one mixing distribution is allowed. The judges can be correlated before conditioning.
- **Shuffled private votes** allow any joint law of votes attached to people. A uniform independent permutation assigns people to positions. Under this rival, waiting, display and assignment cannot change those votes.

## Proof obligations and finite checks

Require a Lean theorem with pinned axiom dependencies for every claim. Any failure leaves that claim open pending diagnosis. Compare integer or rational probabilities exactly. Never round to decide equality.

1. **L634.** Prove both endpoint representations including the continuous uniform integral. Check each nonempty ordered history through length 12 by independently integrating the expanded polynomial and checking the factorial formula. Credit the classical [Blackwell and MacQueen urn representation](https://people.eecs.berkeley.edu/~jordan/courses/281B-spring04/readings/blackwell-macqueen.pdf), pp. 353–354, for the full-visibility precedent.
2. **L635.** Classify all fixed schedules. Derive the previous-pair marginal and new-pair recurrence from the ticket law. Show that agreement constant across distinct pairs forces either full or empty visibility. For sizes 2 through 6, enumerate every schedule and ordered path. Check positive normalized mass, all pair probabilities against an independent recurrence, and the classification. Compare paths with the same tally as a separate symmetry check.
3. **L636.** Prove the same existence criterion for shuffled private votes. Verify the permutation average over all six assignments for the next example.
4. **L637.** In a three-person chain each voter sees only the immediate predecessor. A rival uses one fair binary signal. The middle voter follows it perfectly and the two others follow it independently with probability 2/3. Prove equality at fixed order and separation after shuffling. Check all eight paths.
5. **L638.** Collapse the chain to its tally. Prove equality at every count with a common-propensity rival using uniform mixing in 7/9 of groups and a fair coin in the rest. Prove inequality on ordered paths. Check all counts and all paths.
6. **L639.** Randomly show or hide the first ballot from the second voter while keeping both votes in the log and changing nothing else. Prove the agreement contrast of 1/6, the zero contrast of any invariant law and the unchanged fair marginal. Check both arms against the same shared-judgment law.

The claims concern observable laws. Distinct laws need not give reliable recovery in a small sample. No verdict here applies to C3p's repeated votes, to learning versus imitation, to G4 or to human behavior.

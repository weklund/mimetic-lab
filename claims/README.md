# Claim map: scheme and rules

Status: draft v0.2.67, 2026-12-30. Working file for the lab. Edit claims in `claims.yaml`; this file only defines the scheme.

## Epistemic limit

Formal methods can prove that a model behaves as claimed. Simulation can test whether stated dynamics appear under stated assumptions. Neither can show that Girard's anthropology is true or that it is the best available theory. Every claim here is about a precisely stated proposition, model, or text, never about the theory as a whole.

## Why this scheme

When this scheme was written (vault checked 2026-11-11, commit 62e9777), the Second Brain vault held no existing claim map, no notes on Girard, Sack, or Black, and no formalization scheme. This is therefore the smallest scheme that keeps claims falsifiable, not an adaptation of an existing one.

## Fields (one record per claim)

| Field | Meaning |
|---|---|
| `id` | Stable ID. Prefix: `G` Girard text, `B` Black model, `S` Sack model, `O` other literature, `L` the lab's own model (`eval/models/`), `W` Wes. Never reuse an ID. |
| `priority` | `P0` needed by a first milestone, `P1` supports a milestone, `P2` later. |
| `milestone` | `M1-black-phase-boundary`, `M2-sack-lean`, `M3-literature-map`, `M4a-side-taking`, `M4b-tipping-point`, `M4-minimal-model`, `M5-first-stone`, `M5b-update-order`, `E2-endogenous-hostility`, `E2b-speed`, `E2c-victim-selection`, `E3-expulsion-peace`, `E3b-last-accusation`, `E3c-next-target`, `E3d-marks`, `E3e-object`, `E3f-rivalry`, `E3g-timing`, `E3h-switching`, `R1-robustness`, `C1-model-obstacle`, `C2-bystanders`, `C3-recovery`, `C3b-contagion`, `C3c-shape`, `C3d-crowd`, `C3e-visibility`, `C3f-transmission`, `C3g-reinforcement`, `C3h-spacing`, `C3i-connectivity`, `C3j-evidence`, `C3k-fragility`, `C3l-dissent`, `C3m-persistence`, `C3n-identity`, `C3o-memory`, `C3p-timing`, `I1-identification`, `I2-recovery`, `I3-display`, `I4-motives`, `I5-evidence`, `I6-repetition`, `I7-verification`, `M6a-audience`, `M6b-identification`, `M6c-hostility`, `M6d-commitment`, `M6e-first-answer`, `M6f-after-close`, `M6g-eligible-alternatives`, `M6h-missing-comparison`, `M6i-connected-comparison`, `M6j-uncertain-identity`, `M6k-independent-verification`, `M6l-records`, `M6m-separation`, `M6n-test`, `M6o-feasibility`, `M6p-exclusions`, `M6q-switches`, or `later`. Definitions of done are in `ROADMAP.md` and, when present, in the `done_when` field of the milestone block at the top of `claims.yaml`. |
| `kind` | `textual` (claim about what a text says), `empirical` (about the world), `model` (about a stated model), `theorem` (provable in a stated formal system). |
| `statement` | Wording precise enough to pass or fail. |
| `source` | Work, edition, page or section. Mark `locator: incomplete` when not checked against the primary text. |
| `assumptions` | What the claim needs to hold. For a Black claim, each listed assumption is classified as from Girard (with locator), Black's addition, or a modeling convenience. |
| `depends_on` | Optional. The claim IDs and named assumptions the conclusion uses. Each item is a map with either `claim` (an ID) or `assumption` (a short name also explained in `assumptions`), plus `origin` (`girard`, `black-addition`, or `modeling-convenience`) and `role` (`assumed-not-tested`, `load-bearing`, or `setup`). `load-bearing` means removing the assumption is reported to change the conclusion, with evidence. `setup` means it is part of the run but is not isolated as changing the conclusion. `assumed-not-tested` means the claim takes it as an input and does not test it. An optional `evidence` field cites opened-source support. An optional `note` can scope an entry (for example, which cells of a multi-variant claim). Independent labeled-extension reruns and formal counterexamples may be added later without changing this scheme. |
| `counterexample` | What observation, run, or proof would make it fail. |
| `formalization_delta` | For each existing model: what it drops, adds, or weakens relative to the source claim. |
| `status` | `stated`, `locator-incomplete`, `reported-by-source`, `reproduced`, `failed-reproduction`, `proved-in-lean`, `refuted`. |


## Milestone block

The `milestones` map at the top of `claims.yaml` may carry these fields for each named milestone:

| Field | Meaning |
|---|---|
| `target` | The claim the milestone is organized around. |
| `needs` | Claims that must be in a finished state, or must remain as documented dependencies, for the milestone to close. A G claim in `needs` is never upgraded by a model result (rule 2). |
| `next` | Related claims that are not required to close the milestone. |
| `done_when` | The condition that closes the milestone, including any official verdict path that is still missing. |

`done_when` on this map may be more specific than the matching ROADMAP.md row. If they diverge, this field records it, and the ROADMAP row is aligned in a separate change.

## M6a through M6q scope

L774 is an empirical candidate on the lab map. It remains stated until the lab chooses a human study and completes a separate review and registration. Only the synthetic checks L775 through L788 are scored in M6a. M6b scores L789 through L813 on artificial data only. M6c scores L814 through L833 on linked synthetic judgments and actions. M6d scores L834 through L853 on release, privacy and action eligibility in the synthetic case. M6e scores L854 through L877 on recording an answer, separating audiences and predicting unseen actions. M6f covers L878 through L901 on delayed instructions, competing responses and feasibility. L892 is the missing-response theorem. M6g covers L902 through L908 on static choice sets. Source review and documentation gates receive no empirical verdict. M6h covers five theorems on missing eligible alternatives (L909 through L913) and five exact artificial checks (L914 through L918). M6i covers six theorems on linked markers and joint constraints (L919 through L924) and five exact artificial checks (L925 through L929). M6j covers twelve exact artificial checks on mistaken matches, missed links and changing markers (L930 through L941). M6k covers twelve exact artificial checks on identity verification, dated markers and their combination (L942 through L953). M6l separates eight artificial checks of cue distinctions under source loss (L954 through L961) from the documentary review of eligibility, verification and G5. M6m covers three Lean targets on separation, the sharp margin and the quota boundary (L962 through L964) and three exact artificial checks (L965 through L967). M6n covers five Lean targets on group predictions, numerical scores, mixtures and independent verification (L968 through L972) and four exact artificial checks (L973 through L976). M6o covers seven artificial checks on documentation, robust contrasts and decision budgets (L977 through L983). The outcome-blind protocol review receives no model verdict. M6p covers the sharp count interval and direction criteria (L984 and L985) and eight exact checks of histograms, exclusion sets and voluntary exits (L986 through L993). M6q covers three Lean targets on vote changes and departures (L994 through L996) and seven exact checks of overlapping electorates and record formats (L997 through L1003). L959 stays refuted. The single M6 empirical test remains unused.

## Rules

1. A `model` or `theorem` claim must name the model it is about and link the `G` or `W` claim it stands in for, with the delta written out.
2. A passing reproduction or proof upgrades only the corresponding `B`, `S`, `O`, or `L` claim. It never upgrades a `G` claim.
3. Quotes come only from sources someone on the lab actually opened; secondhand page numbers are marked `via`. Private journal wording is not quoted on the public map until Wes says so.
4. Change log entries go at the bottom of `claims.yaml`.
5. A claim drafted from an assistant's memory is `locator-incomplete`, with a `review_flags` entry saying so, until a person opens the source. Its statement may plan work; it is not evidence.
6. An `L` claim states its pass marks before the run, in `assumptions` or `review_flags`, and records the result whatever it is.
7. A claim about a dynamic model names its update schedule in `assumptions`: all agents at once (synchronous), one at a time or random order, continuous-time simultaneous, or none (a static or fixed-point statement). A result under one schedule is not claimed for another, and a fixed-point statement says so only when it is shown not to depend on the schedule. Until the source is read, a claim records 'schedule unknown' in `review_flags`.

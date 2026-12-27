# The Village · Documenting generative agents

[Roadmap](../ROADMAP.md#the-village-research-track) · [V0a research question](https://github.com/weklund/mimetic-lab/issues/90) · [Copy the study template](odd-llm.template.yaml)

Mimetic Lab uses **ODD+LLM** for Village studies where a language model supplies behavior, constructs inputs or measures outcomes. This includes single-decision probes. A reader should be able to reconstruct what the actor knew, the exact request the model received, how the response became an action and what others learned from it.

The standard follows Justin Downes, Robby Milletich and Newel Hirst, [*ODD+LLM: Specifying LLM-Agent Behavior for Reproducible Social Simulation*, v1](https://arxiv.org/abs/2611.08932v1). See [§3 for the protocol](https://arxiv.org/pdf/2611.08932v1#page=3), [Appendix D for the item IDs](https://arxiv.org/pdf/2611.08932v1#page=14) and [Appendix E for an example](https://arxiv.org/pdf/2611.08932v1#page=16). The YAML layout and review procedure here are local to the lab.

## Keep the two tracks independent

The mathematical track continues with its existing model specifications, preregistrations, proofs, simulations and CI. It requires no LLM, provider credentials or Village results. A Village study may compare against a named mathematical revision. Keep its prompts, estimated response rules and results in the Village study. Any proposed change to a mathematical model needs its own mathematical claim and test. A Village result changes no existing verdict.

## How to document a study

1. **Before collecting outcomes**, copy the [template](odd-llm.template.yaml) into the study directory. Link the question, preregistration, source revision and conditions. Keep all seven ODD sections in order. Start with Purpose, Entities and State Variables, Process Overview and Design Concepts. Insert blocks A–E, then continue with Initialization, Input Data and Submodels. Point to pinned files for exact text, code and parameters so each definition has one source.
2. **For each condition**, identify the base record and every change to it. Distinguish incidental presentation changes from changes to the task or information set. Preserve a rendered example with its input state. Keep hypotheses out of the instructions unless explicitly testing their disclosure.
3. **At reporting**, link a separate run record to the frozen design. Record the actual configuration, dates, observed failures, denominators, deviations, results and uncertainty. Preserve the original plan. Use explicit reasons for inapplicable items and label unknown or inaccessible values. A missing provider fingerprint is unknown even when the model has a public version name.
4. **At review**, reconstruct one ordinary decision and one failure from the artifacts, using a labeled synthetic failure if necessary. Check that the actor could see only the recorded information. Replay parsing and the resulting public event without issuing a fresh model call. Distinguish exact replay of recorded outputs from new samples drawn from a service that may have changed.

## What each block must explain

| Block | Review question |
| --- | --- |
| A · Cognitive architecture | What is visible and remembered at this turn? What can the actor do, and who learns about it? |
| B · Identity | How are histories, constraints and differences assigned, rendered and updated? |
| C · Inference configuration | Which model and settings served each role? Could batching, concurrency or a provider change affect the result? |
| D · Behavioral submodel | How does a state become a request and an output become an observable event? What happens on failure? |
| E · Validation | Which observations could distinguish behavioral sensitivity from artifacts of presentation, sampling or measurement? |

Repeat C's role record for every model function, including judges and embedders. Repeat D's call record for each distinct call site, including memory summaries and classifications. Multiple calls may reference the same role. The [template](odd-llm.template.yaml) separates these records from the system-wide fields.

## One V0a review example

Consider four visibly blank ballots. The following are hypothetical examples of recording a subsequent choice. They illustrate why a fallback needs its own field.

| Model output | Recorded event | What the next actor sees |
| --- | --- | --- |
| Valid explicit abstention | Chosen blank | A blank, if public under the study rules |
| Malformed output, then a valid retry | Failed first attempt and the chosen action on retry | The valid action under the declared retry policy |
| All attempts fail and the simulation inserts a blank | Technical failure and an imposed blank | A blank if the fallback is displayed |

The first and third rows can produce identical public histories. Only the first supplies evidence that an agent chose to abstain. Retain both the raw outcome and the public consequence, and preregister the analysis denominator. Keep refusals distinct from technical failures.

[Behavioral calibration](https://github.com/weklund/mimetic-lab/issues/72) determines whether any comparison to people is warranted. A complete record by itself establishes neither human validity nor a claim about Girard.

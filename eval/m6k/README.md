# M6k · Reproduce Independent Verification of Identity

[Registration](../models/m6k-design.md) · [Report](../models/m6k.md) · [Model](model.py) · [Plans](solver.py) · [Stress test](stress.py) · [Evaluation](exact.py)

Run from the repository root on Python 3.12. M6k uses only the standard library.

```sh
python -X warn_default_encoding -W error::EncodingWarning -m unittest eval.m6k.test_m6k -v
python -X warn_default_encoding -W error::EncodingWarning -m eval.m6k --check
```

The checker recomputes the five registered CSVs, two follow-up CSVs and JSON archive, compares their bytes and verifies the report tables, registered statements and decisions. To overwrite these archives from the model use `python -m eval.m6k --write`. Inputs from M6j are the [model](../m6j/model.py) and [paired counts](../m6j/counterparts.csv). There are no candidate observations or random seeds.

## How to read the archives

* [Coverage](coverage.csv) counts observable records separately from compatible record and truth pairs. N is clean, F a false link, M a missed link and C a marker change. [Pairs](pairs.csv) expands each discordant F and C pair over all masks and selection settings within each disclosure mode.
* [Budgets](budgets.csv) gives counts at each minimum worst-case cost for each menu and target. I asks identity, D asks dated flags and B allows both. Zero means already known. Never means unresolved after every available check. Saved counts strict improvements on the same starting record. It is shown on adaptive rows only.
* [Errors](errors.csv) weights by compatible worlds and available questions. Contradictions, wrong singletons and sign reversals use exact trust. Lost counts truth exclusions under at most one error. The final columns count cautious singleton recoveries. A contradiction has no singleton or reversal.
* [Verdicts](verdicts.csv) and [witnesses](witnesses.json) track all twelve decisions, first examples, absent required examples and first failures. The [ledger](ledger.py) specifies what each conjunction requires.

## Follow-up after review

The [supplementary analysis](followup.py) runs after the registered decisions. [Opportunities](opportunities.csv) separates favorable identity answer patterns from records with at least one favorable pattern. It checks whether requiring both sources for diagnosis coincides with admitting both N and C on each record. The pooled row adds modes without treating them as independent samples.

[Joint errors](joint_errors.csv) separates identity flips from marker flips under full combined audits. Each trial contributes to one outcome under exact trust. The checker reconciles the resulting class and score error counts with the registered margins. These additional tables do not enter any verdict.

## Replay a witness

Position numbers start at zero with all first-event alternatives followed by the second event's alternatives. The two selected people are separate. A null flag is hidden and a null total is unavailable. Weight numbers are in sixths. Score numbers are in units of 1/36. The traversal orders shapes, reported matchings, then visible flags (hidden, zero, one), total (absent, then ascending), selections and weights. Worlds within a report are ordered by true matching and binary vector.

In an adaptive tree `I(i,j)` returns 1 for the same person, 0 for distinct people. `D(i)` returns the dated marker. Follow the returned bit to a leaf with the class or the pair of class and score. In a stress example the named answer alone was inverted. The initial record is unchanged. The answer encoding lists cross-event pairs in lexicographic order, then appearance positions, starting at the least significant bit. Constant checks cannot improve an optimal budget. Full audits include every allowed question, even one whose answer is implied by the disclosures.

The fixed solver checks minimality by both separating conflicting pairs and directly grouping answers for every cheaper candidate. The adaptive solver minimizes worst-case depth over splitting questions and replays its recurrence. Caches share results only within a report for the same target partition, compatible world indices and menu. A separate depth-feasibility search tests smaller grids. The [unit tests](test_m6k.py) also cover direct observations, answer encoding, a strict adaptive saving, unresolved targets, zero weights and signs, one-error neighborhoods and absent witnesses.

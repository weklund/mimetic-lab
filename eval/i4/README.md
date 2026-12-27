# Replaying I4

[Preregistration](../models/i4-design.md) · [Results](../models/i4.md) · [Identification](https://github.com/weklund/mimetic-lab/issues/68) · [CI](../../.github/workflows/enumeration-tests.yml)

From the repository root, use Python 3.12 with the [pinned dependencies](../e2/requirements.txt).

```sh
python -m unittest eval.i4.test_i4 -v
python -m eval.i4 --check
python -m eval.i4.report --check
```

Only `--write` replaces the eight evidence files. The check regenerates each file in memory and compares text exactly. Running the report without its flag writes the graphic. The report checks trial denominators and the correct and wrong columns.

## Reading the evidence

The arms are reliable and paid (A), reliable and unpaid (B), coin and paid (C), coin and unpaid (D). I copies with constant probability. L samples the posterior. S has a coordination payoff. GL and GS are literal copiers with different propensities by arm.

- `exact.json` contains the rational joint laws, all public aliases by design, exact classifier rates, pairwise accuracies and decisions. Joint keys are rule/arm/shown, with shown equal to 0 or 1. Four bits give truth, private cue, partner choice and final ballot in that order.
- `alignment.csv` gives the probability of agreeing with the partner, even when the partner is hidden. `distances.csv` gives all pairwise one-record total variation distances in each view.
- `public.csv` contains conditional probabilities for each true rule and total group budget. Forced ties share credit. Selective outputs include unresolved cases. A half- prefix denotes the fallback mixture. Correct and wrong refer to the selective family decision. `balanced.csv` averages forced recovery over the three primary rules.
- `augmented.csv` compares a specified pair at equal priors. The extra sign is either the state or the private cue. Its agreement with the partner determines one of two strata. The implementation sums over all stratum sizes, then uses the fact that the likelihood ratio moves in opposite directions with the number of matches in the two strata. [Direct small bundles](test_i4.py) check this reduction.
- `verdicts.csv` uses 1 for a satisfied exact condition, 0 for a failed one. For the selective goals the signed margin is the smaller of the correct rate minus 0.8 and 0.05 minus the wrong rate, minimized over the required truths. BC minus ABCD is a difference in probability units. CSV rates are fractions rounded to ten decimals after decisions.

## Replaying the independent draws

The [audit](audit.py) generates the cue, display and ballot before scoring. It shares the model specification. The public audit derives the likelihoods separately from the two conditional match probabilities. The augmented audit shares the integrated single-record weights and scores individual simulated bundles without the cumulative-tail optimization.

NumPy PCG64 is initialized with SeedSequence entropy [98417, stage, indices…]. List indices start at zero. Records are grouped by assigned arm because shuffling the positions leaves the counts unchanged. `audit.json` stores integer counts.

- Stage 0 uses indices in (I, L, S, GL, GS), ABCD and (hidden, shown). Each joint entry lists counts for 0000 through 1111 among 65,536 records.
- Stage 1 uses indices in ILS and (A, AB, AC, AD, BC, ABCD), then the total budget and half-strength indicator. Each public entry gives forced credits in sixths for I, L and S, then counts of selective I, L, S and unresolved decisions among 16,384 trials.
- Stage 2 uses pair index (L versus GL, S versus GS), extra sign index (state, cue) and side index (primary, copier). Each pair entry holds correct credits in halves for 16,384 trials per side. Divide their sum by 65,536 to obtain balanced accuracy. Simulation only checks the calculation.

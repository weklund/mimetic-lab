# Replaying I2

[Preregistration](../models/i2-design.md) · [Results](../models/i2.md) · [CI](../../.github/workflows/enumeration-tests.yml)

Use Python 3.12 with the repository's [pinned dependencies](../e2/requirements.txt). From the repository root run

```sh
python -m unittest eval.i2.test_i2 -v
python -m eval.i2 --check
python -m eval.i2.report --check
```

The second command regenerates six files in memory and compares them byte for byte with the archive. Only `--write` replaces them. The last command checks the first crossings against the rounded curves and checks the chart. Omitting `--check` from the report command writes just the chart.

## Reading the evidence

Probabilities are fractions of one. CSV values are rendered to ten decimal places, so small numerical differences may print as zero. All decisions precede rounding.

- `recovery.csv` lists every generator at N = 1 through 512. The columns forced_c and forced_j include half the tie mass. The fields call_c, call_j and unresolved partition all selective trials. Coverage is the sum of the first two. Given only the tally, the locked models always tie.
- `probes.csv` reports information probability, agreement given information, and unconditional rejection probability. The eligibility condition in triples is disagreement of the first two voters.
- `transfer.csv` uses PAR, PBR, LAR and LBR from [C3m](../c3m/model.py). The first character chooses four overrides or one. The second identifies the earlier assigned voter. R means reversal. The scored voter is always B at 79. Information requires eligibility and a nonblank response. The sham has identical information probability and conditional agreement of one half. Error columns give absolute differences between two methods of computing power.
- `summary.json` records first crossings, selected exact fractions and the numerical cross-check bound. `verdicts.csv` gives the least favorable result for each claim. L641 uses the minimum of the two correct rates minus 0.8 and the two differences between 0.05 and the wrong rates.
- `audit.json` contains integer counts. A triple entry ending in paths gives 000 through 111 in chronological order over 16,384 × 256 records. Classification lists forced C, selective C, selective J and unresolved counts. Probe and bundle entries count rejections out of 16,384 trials. World entries give eligible groups, matches and misses out of 32,768. These last two counts sum to the informative count.

## Streams and dependence

All indices are zero based. PCG64 uses NumPy SeedSequence with [96240, stage, indices…]. Stage 0 simulates ordinary triples, stage 1 randomized triples. Their one index follows CJHSDW (chain, judgment, fixed expert, shuffled expert, changing signal, weaker copying). Classification sees only ballots and a tie coin. The truth label selects a generator outside the classifier.

Stages 2–4 begin with the rule index in UWRVT (C3p response families), the route index in 1100, 0011 and the assignment index in PAR, PBR, LAR, LBR. Stage 2 supplies histories through 78 shared across display designs. Stage 3 appends natural or assigned (0 or 1) for the final display, private sign and ballot. Its sham and real conditions share the scored sign. Stage 4 adds both the design index and the sham indicator and samples category counts from integrated probabilities. Simulated comparisons need not be independent. They check the calculations and never change an estimated threshold.

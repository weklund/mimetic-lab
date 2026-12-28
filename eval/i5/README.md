# Replaying I5

[Design](../models/i5-design.md) · [Results](../models/i5.md) · [Identification #68](https://github.com/weklund/mimetic-lab/issues/68) · [CI](../../.github/workflows/enumeration-tests.yml)

From the repository root use Python 3.12 and the [pinned packages](../e2/requirements.txt).

```sh
python -m unittest eval.i5.test_i5 -v
python -m eval.i5 --check
python -m eval.i5.report --check
```

The study runs up to four independent settings at a time. Checking recomputes the evidence in memory and compares every file byte for byte. To replace the evidence use `python -m eval.i5 --write`. Run the report without its flag to update the chart.

## Reading the files

- [channels.csv](channels.csv) gives one-record total variation between the designated rules at a common error rate, the chance Z confirms D, the difference in ballot alignment between confirming and conflicting reports, and disagreement between two reports of the same cue. The diagnostic 4/27 appears in both arms for these population summaries.
- [recovery.csv](recovery.csv) gives the two forced and three selective outcomes under each true rule. The suffixes primary and copier indicate the chosen rule. In B these are L and GL. In C they are S and GS. The error column gives the actual flip rate, assumed gives the analyst's rate. All trials have 512 groups. The measured column counts those with a report. Balanced accuracy averages the two correct forced probabilities at the same setting. Error among calls divides the wrong selective probability by the sum of the two selective call probabilities. Blank means no calls. Consult exact fractions for rare events.
- [exact.json](exact.json) retains the underlying rational values, including the full observed cells. Keys are rule, arm, error fraction and number of reports separated by colons. Bits are Z, optionally Z', then D and Y. [verdicts.csv](verdicts.csv) uses 1 for a passing algebraic check and 0 for a failure. Quantities in tables are in probability units. Rounding to ten decimal places follows the decisions.
- [audit.json](audit.json) records fresh simulations. SeedSequence entropy is [98517, pair, condition, side]. Pair 0 is B, pair 1 is C. Conditions in order from zero are 384 at 5%, 512 at 10%, 512 at 20%, 512 at 50% and, in C alone, 512 at 4/27. Side 0 is primary and side 1 copier. Each stream uses PCG64 for 16,384 bundles of 512 independent groups in blocks of 256. Both analysts use the same simulated records at full coverage. Divide the first two counts by 32,768 for forced rates with half credit for ties. Divide the next three by 16,384 for primary, copier and unresolved rates.

## Computation

[Channel laws](laws.py) start from the exact I4 joint probabilities marginalized to the cue, display and vote. [Recovery](exact.py) groups on whether Z confirms D. For each possible number of conflicting reports and aligned votes among them, there are three cutoffs for aligned votes among confirming reports. The likelihood ratio rises with that last count. The cutoffs advance monotonically as conflicting-group alignment increases. A cumulative binomial sum on either side of each cutoff counts every possible table, including the multinomial multiplicity. Assumed probabilities determine the boundaries. True probabilities supply all masses. Integer comparisons preserve ties and inclusive thresholds.

[Tests](test_i5.py) also enumerate short ordered bundles directly, including the actual public-only records. A separate exact check derives the four cell probabilities from the I4 conditional rates and enumerates all count patterns at 6, 10 and 48 measured groups. It compares all five outputs for both generators across 78 cases, including incorrect assumptions about the error rate. The smaller samples test forced decisions. At 48 reports, both confident labels and abstention occur whenever the assumed error is below one half on this test grid.

[The audit](audit.py) draws the state and cue, display and action, then corrupts the saved cue independently. Drawing independent report errors last has the same distribution as recording before display because recording has no behavioral effect. Groups are exchangeable, so measuring the first M implements the fixed quota in distribution. The audit builds its own likelihoods from conditional agreement rates and scores full products without cumulative cutoffs. The audit checks the calculation under the same behavioral assumptions.

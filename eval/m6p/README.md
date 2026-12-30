# Reproduce M6p

[Registration](../models/m6p-design.md) · [Report](../models/m6p.md) · [Proof](../../lean/SackTheorem/ExclusionSets.lean) · [Axiom checks](../../lean/SackTheorem/ExclusionSetsAxiomAudit.lean)

Run from the repository root using Python 3.12 and the standard library.

```sh
python -m unittest eval.m6p.test_m6p -v
python -m eval.m6p --check
python -m eval.m6p.audit
(cd lean && lake build)
```

The Python programs take no candidate data, network input or random seed. The optional `--write` mode replaces the twelve artificial CSV archives. The read-only checker compares them byte for byte and verifies registration integrity, statements, decisions, axiom guard coverage, inclusion of the audit in the main Lean module and report tables. Only Lean checks actual proof dependencies. The root build uses the pinned toolchain and library versions.

## Read one setting

Encode people 0, 1 and 2 as bits worth 1, 2 and 4. Thus mask 5 means {0,2} and mask 7 means everyone. The four rules V, D, W and A give priority to 0, 1, 2 and nobody respectively. The baseline vote probability is b. Add s times the candidate's weight. The group uses shared thresholds within voters with probability h. Exits happen before the group's single simultaneous round.

* [histograms](histograms.csv) contains one row per size. Complete rows count unordered samples with repetitions over eight possible results. Retained records merge the three pair categories. [examples](examples.csv) uses mask order 0 through 7.
* [laws](laws.csv) gives the conditional probabilities set0 through set7 for each b, s, h, rule and stayer mask. A roster with fewer than two people always has set0. [profiles](profiles.csv) gives the pre-vote distribution stay0 through stay7 for each vector e0, e1, e2 of exit rates. Multiply the two entries for the same stayer mask to recover a joint mass. No ballot corresponds to masks 0, 1, 2 or 4 in the stayer table.
* [fixed](fixed.csv) concerns the complete roster. inc is inclusion, alone is exclusive selection and given_one conditions on a singleton. The change compares the two pure modes, so it repeats across h. [distances](distances.csv) gives pairwise total variation, half the sum of absolute probability differences. [accuracy](accuracy.csv) compares optimal equal-prior recognition by set, singleton name with residual, or count. Its gap is V minus the largest rival on person 0 inclusion.
* [exits](exits.csv) gives each b, s, h and profile. The first four probabilities partition the original opportunities under V. opp is probability of facing a ballot. adj divides inclusion by that probability. A dash denotes an undefined ratio. gone counts all departures and exclusions together. The three sign columns use person 0 minus person 1 under V. D0, W0 and A0 give rival inclusion probabilities for person 0. joint observes both sets and bare observes exclusions alone.
* [exit_summary](exit_summary.csv) summarizes positive signals. [witnesses](witnesses.csv) gives first examples in registration order. [uncertain](uncertain.csv) permits different exit vectors for the two sides. Its high is a maximum across all three rivals and all 27 capped profiles. [verdicts](verdicts.csv) records the first failed clause for each refuted finite statement. For L993 the missing witness is a positive gap.

For example, this reconstructs the law for V in the first failure of opportunity adjustment using archived factors.

```python
from fractions import Fraction as F
from eval.m6p.audit import read

profile = next(r for r in read("profiles") if r["profile"] == "50")
rows = [r for r in read("laws") if r["b"] == r["s"] == "1/8"
        and r["h"] == "0" and r["rule"] == "V"]
law = [sum(F(profile["stay" + r["stay"]]) * F(r[f"set{m}"]) for r in rows)
       for m in range(8)]
assert sum(law) == 1
print([sum(law[m] for m in range(8) if m & bit) for bit in (1, 2, 4)])
```

## Cross-checks

The [pairwise regression test](test_m6p.py) recomputes all 648 distances as one minus the overlap of the two probability distributions. It checks the [exploratory comparison](../models/m6p.md#exploratory-comparison-of-pairs-of-rules) and locates its ties alongside the separate four-rule accuracy result.

[ballot.py](ballot.py) partitions each voter's unit interval at their vote thresholds in shared mode and enumerates directed vote patterns in independent mode. [independent.py](independent.py) computes the probability that every member of a specified subset is excluded. With two or three stayers, each target needs every other vote. In shared mode each voter must clear the most restrictive required threshold. Multiplying across voters and inverting by inclusion-exclusion gives all exact set probabilities. That shortcut would need revision for larger rosters. The program separately conditions on the other two people's departures to verify individual risks.

[experiment.py](experiment.py) fits no parameters. It checks every registered clause, computes all summaries and preserves the first failure. [audit.py](audit.py) recounts the histograms via multisets of outcomes, constructs stayer probabilities by counting 64 equally likely draws and reconstructs joint classification accuracy and the individual exit comparisons from the saved factors. It reuses the conditional law archive. The separate inversion above checks how those laws were generated. The [tests](test_m6p.py) cover ties, departures, invalid votes, signal controls, the observed counterexamples and publication integrity.

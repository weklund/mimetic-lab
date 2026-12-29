# M6o · Reproduce the design screen

[Registration](../models/m6o-design.md) · [Report](../models/m6o.md) · [Reading log](evidence.md) · [Blank form](blank.md)

From the repository root with Python 3.12 and the standard library, run

```sh
python -m unittest eval.m6o.test_m6o -v
python -m eval.m6o --check
python -m eval.m6o.audit
```

The first command includes the counterexamples, sensitivity limits, quarantine checks and registration checks. The second recomputes the artificial results and compares all eleven generated CSVs byte for byte. It checks the frozen design and ratings against their digests, verifies the registration text and decisions against the claim map and checks the published tables. The third independently checks the clean distinctions and decision budgets. There is no network call, source ingestion or outcome reader. The optional `--write` switch replaces generated CSVs only. It cannot change the registration, documentary ratings, claims or report.

## Read a mask

The reference values are **V = 100, D = 010, W = 001, A = 000** in person order 0, 1, 2. A mask bit set to one means **unknown**. Bits from least significant to most significant are V0 V1 V2 D0 D1 D2 W0 W1 W2 A0 A1 A2. Group indicators have their own three-bit encoding with bit i for person i.

1. Find the decimal mask in [masks.csv](masks.csv). Each contrast points to a pattern of eight lower and upper group probability bounds, with the unrestricted sign recorded separately. Identical patterns are evaluated once. V:DWA means V against all mixtures of D, W and A.
2. Join the pattern number to [patterns.csv](patterns.csv). Choose s and e before looking at any choices. The selected indicator maximizes the minimum difference p1 − p0. The boundary is the error rate at which strict advantage disappears for that signal. A constant group with zero difference carries no budget. The unrestricted result concerns clean separation only.
3. For positive differences use [budgets.csv](budgets.csv) keyed by p0 and p1. The smallest independent group count is n and the upper-tail cutoff is k. The size and power columns give outward bounds in parts per million. A positive gap may still require more than the search cap. Four repeated ballots in the same group count as one decision under perfect dependence.

For example, mask 12 removes V2 and D0. To reproduce the failure of group separation at full signal, use

```python
from eval.m6o.choice import PRIMARY, comparisons, families, optimize

bounds, unrestricted = dict(comparisons(families(12)))[PRIMARY]
print(optimize(bounds).gap, unrestricted)  # 0 True
```

## Independent checks

[choice.py](choice.py) compares each indicator to an [M6n certificate](../m6n/certificates.py) on the unrestricted problem. [audit.py](audit.py) reconstructs possible laws in sixths from binary completions. It tests the six permutations of a score with minimum 0, maximum 1 and a variable middle value. Each pair of laws imposes a strict linear inequality on that value. A nonempty interval inside [0,1] implies a separating score. An endpoint satisfying every strict inequality also has a neighborhood on the inside. Singleton and complementary group differences check the indicator gap.

[power.py](power.py) follows the smallest size-valid binomial cutoff. Adding a trial can move that cutoff by at most one because a Bernoulli variable adds zero or one. The code updates exact integer numerators for the upper tail and its boundary mass at each n. It checks tail probabilities directly at the first feasible n. The independent audit instead convolves the full distribution at every size and rescans the possible cutoffs. No monotonicity of achieved power in n is assumed.

[exact.py](exact.py) generates the [minimum documentation](minimum.csv), [source losses](losses.csv), [sensitivity](sensitivity.csv), [complete primary grid](complete.csv), [score comparison](scores.csv), [coverage counts](checks.csv) and [decisions](verdicts.csv). [protection.csv](protection.csv) is the exploratory rule checked after the first run. The [manual ledger](ratings.csv) is a frozen input. Code checks its recorded disposition. Search completeness, reading boundaries and actual behavior are outside that verification.

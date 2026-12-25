# E2b · The Speed of the Snowball

**Squared copying shortened the wait for unanimity in all four comparisons. It failed all four tests of increasing recruitment within a run.** The [claim map](../../claims/claims.yaml) records L13 as reproduced and L14 as refuted on this grid.

In one 20-person run, support for person 19 went from 9 to 19 to 19 votes over two equal intervals. The group reached unanimity in round four. The first gain was ten votes. The second was zero. This was fast, but the gains did not accelerate.

## How the comparison works

[E2](e2.md) suggested a timing effect. We [registered the new tests](https://github.com/weklund/mimetic-lab/blob/079207934171377d00af7e86e3eef09de2b0694b/eval/models/e2b-design.md) before implementing E2b. Each size uses 100 fresh seeds (1000 through 1099) matched across eight arms. All 1,600 runs continue for 600 synchronous rounds with no removal. At 40 people a vote of 38 out of 39 can now be followed by an exact hit. E2 stopped at that trigger.

With **possession** rivalry, someone can target a holder for possessing an object they want. With **shared desire**, the holder must also want that object. Both rules require similar prestige. Linear copying gives each eligible target weight proportional to its local count including the provisional vote. Squared copying squares that count. The only change within each scored pair is the exponent.

For both claims every row must clear its effect threshold and a paired one-sided exact sign test with p at most 0.00625 (0.05 divided by eight tests). Ties count in the effect estimates and drop out of the sign test. The sign test assesses direction among discordant pairs. Significance alone cannot meet the effect threshold.

## L13 · Time to exact unanimity

A hit requires every person except the victim to target that victim. For a first hit at round T the wait is T - 1 completed rounds. A miss contributes 600. This keeps slow and unsuccessful trajectories in the comparison. Each row must cut mean wait by at least 20%.

| People | Rivalry | Hits per 100, linear / squared | Mean wait, linear / squared | Reduction | Squared faster / tied / slower | One-sided p |
|---:|---|---:|---:|---:|---:|---:|
| 20 | Possession | 95 / 100 | 158.21 / 16.99 | 89.3% | 89 / 5 / 6 | 2.35e-20 |
| 20 | Shared desire | 99 / 100 | 52.66 / 14.56 | 72.4% | 42 / 57 / 1 | 5.00e-12 |
| 40 | Possession | 39 / 100 | 481.36 / 62.47 | 87.0% | 96 / 0 / 4 | 3.22e-24 |
| 40 | Shared desire | 67 / 100 | 268.17 / 27.05 | 89.9% | 64 / 35 / 1 | 1.79e-18 |

The means reflect both when unanimity arrived and whether it arrived within 600 rounds. At 40 with shared desire the median hit round among successful runs alone was 14 for linear and 14.5 for squared copying. That comparison leaves out 33 linear misses. At 20 with shared desire most pairs tied. The average reduction does not mean every run sped up.

## L14 · Growth within each trajectory

At the first crossing of 20% support, follow the leader at that moment for two successive two-round intervals. Ties go to the lowest ID. Count a success only when the second gain exceeds a strictly positive first gain. Someone else can become the first unanimous target. All 800 scored runs had complete windows. Each row must show at least ten additional successes per 100 under squared copying.

| People | Rivalry | Accelerating per 100, linear / squared | Difference per 100 | Squared only / same / linear only | One-sided p |
|---:|---|---:|---:|---:|---:|
| 20 | Possession | 9 / 13 | +4 | 10 / 84 / 6 | 0.227 |
| 20 | Shared desire | 0 / 0 | 0 | 0 / 100 / 0 | 1 |
| 40 | Possession | 10 / 13 | +3 | 13 / 77 / 10 | 0.339 |
| 40 | Shared desire | 2 / 1 | -1 | 0 / 99 / 1 | 1 |

**An exploratory ceiling check** helps explain why the two tests can disagree. After a large first gain there may be too few votes left to exceed it. In the squared shared-desire arm this happened in 89 of 100 runs at 20 people and 78 of 100 at 40. The corresponding linear counts were 79 and 70. In contrast it happened in only one squared possession run at 40, where L14 also failed. The ceiling alone cannot account for all four failures.

The [per-run table](../e2b/outcomes.csv) makes this check reproducible. For each complete window count rows where `gain1 >= n - 1 - c2`. The opening example is seed 1000, `shared_2`, N = 20. For a positive example, seed 1003 in `possession_2` at the same size follows person 7 through 10, 12 and 17 votes. The gains are two and five. Both examples retain the registered windows.

Girard describes false starts before a sudden collapse in the CBC interviews with David Cayley. In the Hoover interview he connects increasing speed to a growing conviction about guilt. L14 tests one interpretation using two intervals after the first 20% crossing. It neither observes belief nor rules out a later rapid collapse around another person.

## Who drew the votes? An exploratory follow-up

Across both sizes and both exponents, 700 of 800 scored runs reached exact unanimity. The other 100 have no first unanimous target to compare. In **231 of 700** the leader at the first 20% crossing differed from the first unanimous target. In **219 of 700** someone else became a unanimous target later, before the end of round 600.

| Rivalry | Runs | Exact hits | Early leader differs from first unanimous target | Another unanimous target later |
|---|---:|---:|---:|---:|
| Possession | 400 | 334 | 181/334 (54.2%) | 85/334 (25.4%) |
| Shared desire | 400 | 366 | 50/366 (13.7%) | 134/366 (36.6%) |
| Combined | 800 | 700 | 231/700 (33.0%) | 219/700 (31.3%) |

The last two columns can overlap. For example, at N = 20, seed 1000 in `possession_2`, person 16 led early. Person 19 was the first unanimous target at round 8, then person 16 was unanimous at round 369. We count each run at most once per column. A break in unanimity followed by a return to the same person does not count as a change of target.

These post hoc counts mix exponents and condition on reaching unanimity. An earlier first hit allows longer follow-up. The second count measures whether a different unanimous target ever appeared, leaving uninterrupted persistence as a separate question. No one was expelled. Neither count scores G4 or changes L13 or L14.

## Where hostility begins

Every scored run developed hostility. The median onset round under both exponents was one with possession rivalry and 3.5 and four with shared desire at 20 and 40 people respectively. A shared desire can already exist at initialization. The following controls separate initial overlap from overlap created by copying. Each entry counts runs out of 100.

| Control | Exponent | Initial shared matches, 20 / 40 | Hostility, 20 / 40 | Exact hits, 20 / 40 |
|---|---:|---:|---:|---:|
| Fixed desires, ordinary start | 1 | 64 / 67 | 64 / 67 | 64 / 52 |
| Fixed desires, ordinary start | 2 | 64 / 67 | 64 / 67 | 64 / 67 |
| No initial match, copying enabled | 2 | 0 / 0 | 100 / 100 | 100 / 99 |
| No initial match, copying disabled | 2 | 0 / 0 | 0 / 0 | 0 / 0 |

Here an initial match requires the holder and at least one other person to want that holder's object, before applying the prestige filter. In the last two rows every holder starts wanting a different object from the one held. With copying enabled, the median first hostility appeared in round 11 at 20 people and 10.5 at 40. Without copying, no match could form. All 200 histories stayed empty, as required by construction.

These controls show how copying can open a path to rivalry under the stricter rule. They do not establish that the holder served as the model, or that imitation was necessary under ordinary initialization. A chance overlap also satisfies the shared-desire rule. The lab models a collision over a held object without requiring the holder to have directed the other person's desire to it. Reciprocal hostility proposals do not represent desire being reinforced by imitation. E2b assumes the route from conflict to hostility. It leaves L2 and the Girard text claims unchanged. Neither test measures permanence, guilt or peace after expulsion.

## Reproduction

From the repository root with Python 3.12, use the [pinned packages](../e2/requirements.txt).

```sh
python -m pip install -r eval/e2/requirements.txt
python -m eval.e2b
python -m eval.e2b --replay
python -m eval.e2b.followup
python -m eval.e2b --case 20 shared_2 1000
python -m unittest eval.e2.test_e2 eval.e2b.test_e2b -v
```

The [identity follow-up](../e2b/followup.py) checks both descriptive counts against the original archive. The default command rescores the [archived histories](../e2b/trials.jsonl.gz) and checks the decoded JSONL digest, per-run table and [results](../e2b/results.json). Replay also regenerates every record from its inputs. The explicit `--write` command generates, replays and replaces all three artifacts. IDs are zero-based, -1 marks an abstention and update times start at one. Blank ledger fields indicate an unobserved event or unavailable window.

The [simulator](../e2b/model.py) uses the [E2 transition](../e2/model.py) with a shared-desire switch. The [scorer](../e2b/score.py) derives both outcomes from individual target vectors. [Tests](../e2b/test_e2b.py) cover the old-state rivalry gate, matching, the last observation, changing leaders, the direction test and replay. These are lab simulations, separate from the Black reproduction contract.

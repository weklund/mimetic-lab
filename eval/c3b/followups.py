"""Post-review diagnostics on the published C3b archive. No generating or fitting."""

import argparse
from collections import Counter
import gzip
import json
from pathlib import Path

import numpy as np

from eval.c3.design import GRAPHS
from .design import ARMS, BLOCKS, BUDGETS, LABELS, SCHEDULE
from .direct import worlds
from .generate import REPS, SETTINGS
from .predict import classify, log_tables, project
from .score import open_key

ROOT = Path(__file__).parent
U = LABELS.index("U")


def growth():
    """The silent opening tracks Alex. Else track the imposed target."""
    archive = json.loads((ROOT / "direct.json").read_text())["worlds"]
    results = {}
    for rule, cells in archive.items():
        series = {}
        for name, scene in worlds():
            target = "C" if scene.opening == "C" else "A"
            votes = [100*cells[name][target+str(i)] for i in range(1, 5)]
            gains = np.diff(votes)
            # Avoid classifying floating point residue as positive growth.
            increasing = np.diff(gains) > 1e-10
            positive = gains > 1e-10
            series[name] = dict(
                target=target, gains=gains.round(8).tolist(),
                all_three=bool(positive.all() and increasing.all()),
                last_two=bool(positive[1:].all() and increasing[1]))
        results[rule] = series
    return results


def w_rows():
    key = ROOT / "key.json"
    open_key(ROOT, key)
    labels = json.loads(key.read_bytes())["keys"]

    def read(name):
        with gzip.open(ROOT / name, "rb") as f:
            return np.frombuffer(f.read(), dtype=np.uint8)
    obs = read("observations.bin.gz").reshape(len(labels), -1)
    calls = read("calls.bin.gz").reshape(len(labels), 3, 3, 2, 5)
    for g, graph in enumerate(GRAPHS):
        tables = {scene: log_tables(scene, graph) for scene in set(SCHEDULE)}
        for setting in SETTINGS:
            idx = [i for i, (c, h, r, _) in enumerate(labels)
                   if (c, h, r) == (setting, graph, "W")]
            if len(idx) != REPS or not (obs[idx, 0] == g).all():
                raise ValueError("bad W sample")
            batch = obs[idx, 1:].reshape(REPS, len(SCHEDULE), 2)
            for a, arm in enumerate(ARMS):
                data = batch[:, 96*a:96*(a+1)]
                logs = np.empty((2, REPS, 96, len(LABELS)))
                for v in range(2):
                    codes = project(data, v)
                    for j in range(96):
                        logs[v, :, j] = tables[BLOCKS[arm][j % 24]][v][codes[:, j]]
                for b, n in enumerate(BUDGETS):
                    for v in range(2):
                        actual = classify(logs[v, :, :n].sum(axis=1))
                        if not np.array_equal(actual, calls[idx, a, b, v]):
                            raise ValueError("frozen W predictions changed")
                yield (setting, arm), logs


def summary(logs, n, arm):
    if LABELS[-1] != "U":
        raise ValueError("diagnostics expect U last")
    # Select each case's strongest alternative using full evidence, then
    # keep that rival fixed when separating votes from conditional reports.
    votes, full = logs[:, :, :n]
    score = full.sum(axis=1)
    rival = score[:, :U].argmax(axis=1)
    cases = np.arange(len(score))

    def advantage(x):
        return x[:, :, U] - x[cases, :, rival]

    ballot = advantage(votes)
    both = advantage(full)
    extra = both - ballot
    margin = both.sum(axis=1)
    vote_scores = votes.sum(axis=1)
    vote_margin = vote_scores[:, U] - vote_scores[:, :U].max(axis=1)
    called = classify(score)[:, 0] == U
    public = classify(vote_scores)[:, 0] == U

    def avg(x):
        return round(float(np.mean(x)), 8)

    cells = {scene: name for name, scene in worlds()}
    contributions = []
    for j, scene in enumerate(BLOCKS[arm]):
        contributions.append(dict(scene=cells.get(scene, f"C{j//3+1}"),
                                  votes=avg(ballot[:, j::24]), reports=avg(extra[:, j::24]),
                                  joint=avg(both[:, j::24])))
    return dict(n=len(score), vote_calls=int(public.sum()), calls=int(called.sum()),
                added=int((called & ~public).sum()), lost=int((public & ~called).sum()),
                rivals=dict(Counter(LABELS[i] for i in rival)),
                median_vote_margin=round(float(np.median(vote_margin)), 8),
                median_margin=round(float(np.median(margin)), 8),
                mean_margin=avg(margin), votes=avg(ballot.sum(axis=1)),
                reports=avg(extra.sum(axis=1)), per_group=contributions)


def margins():
    pool = {}
    for key, logs in w_rows():
        pool.setdefault(key, []).append(logs)
    return {f"{c}.{a}.{n}": summary(np.concatenate(pair, axis=1), n, a)
            for (c, a), pair in pool.items() for n in BUDGETS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    out = json.dumps(dict(growth=growth(), margins=margins()), indent=2, allow_nan=False)
    if args.check:
        if json.loads(out) != json.loads((ROOT / "followups.json").read_text()):
            raise ValueError("C3b follow-ups changed")
        print("Verified C3b growth and omitted-rule diagnostics")
    else:
        print(out)


if __name__ == "__main__":
    main()

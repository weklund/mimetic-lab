"""M6f fixed series. Each trial has different observers in every arm."""

from hashlib import sha256

import numpy as np

from .inference import evaluate
from .laws import ROWS, SIZES, TRIALS, UNIT, WORLDS, law, probes, require


def observations(rng, cells, loss, h, shared, trials):
    counts = np.zeros((trials, len(cells), 4), dtype=np.int64)
    for k, ((target, _, abstain), missing) in enumerate(zip(cells, loss, strict=True)):
        if shared:
            positive = 16*rng.binomial(h//16, .5, size=trials)
            groups = ((positive, 30000), (h-positive, -30000))
        else:
            groups = ((h, 0),)
        for size, bump in groups:
            skips = rng.binomial(size, int(missing)/UNIT, size=trials)
            t = int(target)+bump
            chosen = rng.binomial(size-skips, t/UNIT, size=trials)
            rest = size-skips-chosen
            insufficient = rng.binomial(rest, int(abstain)/(UNIT-t), size=trials)
            counts[:, k] += np.stack([chosen, rest-insufficient, insufficient, skips], 1)
    require((counts.sum(2) == h).all() and counts.min() >= 0, "ballots")
    return counts


def simulate(job):
    stage, i, j = job
    label = (WORLDS if stage == 1 else ROWS)[i]
    seed = [106660, stage, i, j]
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed)))
    h = SIZES[j]*(4 if stage == 3 else 1)
    cells, loss, shared = law(stage, label)
    counts = observations(rng, cells, loss, h, shared, TRIALS)
    answers = np.empty((TRIALS, 0), dtype=np.int64)
    if stage == 1:
        answers = np.column_stack([rng.binomial(h, int(p)/UNIT, size=TRIALS) for p in probes(label)])
    digest = sha256(counts.astype("<u2").tobytes()+answers.astype("<u2").tobytes()).hexdigest()
    events, measures = evaluate(counts, answers, stage, label, h, j, shared)
    return dict(stage=stage, label=label, h=h, total=h*(len(cells)+answers.shape[1]),
                seed=seed, digest=digest, totals=counts.sum(0).tolist(), probes=answers.sum(0).tolist(),
                events={k: int(mask.sum()) for k, mask in events.items()},
                estimates={k: {field: round(v, 12) for field, v in estimate.items()}
                           for k, estimate in measures.items()})

"""Full verification with one corrupt answer and no repeat queries."""

from collections import Counter
from dataclasses import asdict

from .model import bits
from .solver import grouped


def faults(state, menu, answers):
    """Enumerate labeled flips. Keep all originally allowed questions, even constant ones."""
    groups = grouped(answers, state, menu)
    questions = tuple(bits(menu))
    neighborhoods = {}
    for actual in state:
        for bit in questions:
            observed = (answers[actual] & menu) ^ bit
            if observed not in neighborhoods:
                exact = groups.get(observed, ())
                possible = list(exact)
                for other in questions:
                    possible.extend(groups.get(observed ^ other, ()))
                neighborhoods[observed] = exact, tuple(possible)
            yield actual, bit, *neighborhoods[observed]


def summarize(labels, members):
    kinds = {labels["class"][i] for i in members}
    scores = {labels["score"][i] for i in members}
    signs = {labels["sign"][i] for i in members}
    return kinds, scores, signs


def stress(trials, name, labels, worlds, questions, ledger, record):
    counts = Counter()
    summaries = {}

    def values(members):
        if members not in summaries:
            summaries[members] = summarize(labels, members)
        return summaries[members]

    for actual, bit, exact, cautious in trials:
        counts["trials"] += 1
        counts["lost"] += actual not in cautious
        if actual not in cautious:
            ledger.check(953, False, record, menu=name, actual=actual, bit=bit)

        kinds, scores, _ = values(cautious)
        single_k, single_s = len(kinds) == 1, len(scores) == 1
        counts["safe_class"] += single_k
        counts["safe_score"] += single_s
        counts["safe_joint"] += single_k and single_s
        examples = []
        if not single_k:
            examples.append("cautious_class_ambiguous")
        if not single_s:
            examples.append("cautious_score_ambiguous")
        if not exact:
            counts["contradictions"] += 1
        else:
            trusted_kinds, trusted_scores, signs = values(exact)
            if len(trusted_kinds) == 1 and labels["class"][actual] not in trusted_kinds:
                counts["wrong_class"] += 1
                examples.append("wrong_class")
            if len(trusted_scores) == 1 and labels["score"][actual] not in trusted_scores:
                counts["wrong_score"] += 1
            if 0 not in signs and signs == {-labels["sign"][actual]}:
                counts["reversals"] += 1
                examples.append("reversal")
        if name == "B":
            for key in examples:
                if key not in ledger.examples:
                    ledger.witness(key, record, actual=asdict(worlds[actual]),
                                   actual_score=labels["score"][actual],
                                   flipped=questions.name(bit),
                                   trusting=[asdict(worlds[i]) for i in exact],
                                   trusted_scores=sorted(values(exact)[1]),
                                   cautious_classes=sorted(kinds), cautious_scores=sorted(scores))
    return counts

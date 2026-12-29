"""Bookkeeping for preregistered conjunctions and their witness requirements."""

from collections import Counter

REQUIRED = {
    "clean_or_change": 944,
    "favorable_identity": 945,
    "miss_ruled_out": 947,
    "need_both": 948,
    "adaptive_class": 950,
    "adaptive_joint": 951,
    "wrong_class": 952,
    "reversal": 952,
    "cautious_class_ambiguous": 953,
    "cautious_score_ambiguous": 953,
}


class Ledger:
    def __init__(self):
        self.checks = Counter()
        self.errors = Counter()
        self.examples = {}
        self.failures = {}

    def check(self, number, passed, context, **details):
        self.checks[number] += 1
        if not passed:
            self.errors[number] += 1
            self.failures.setdefault(f"L{number}", {**context, **details})

    def witness(self, key, context, **details):
        if key not in REQUIRED:
            raise ValueError(key)
        self.examples.setdefault(key, {**context, **details})

    def finish(self):
        for key, number in REQUIRED.items():
            self.check(number, key in self.examples, {"missing": key})
        rows = []
        for number in range(942, 954):
            if not self.checks[number]:
                raise ValueError(f"unvisited L{number}")
            errors = self.errors[number]
            rows.append(dict(claim=f"L{number}", status="refuted" if errors else "reproduced",
                             errors=errors))
        missing = sorted(REQUIRED.keys() - self.examples.keys())
        return rows, dict(examples=self.examples, failures=self.failures, missing=missing)

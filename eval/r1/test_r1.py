"""Small cases independent of the registered outcomes."""

from dataclasses import replace
from unittest import TestCase

from .engine import GRID, Population, State, Tape, choose, delete, publish, transition
from .experiment import FULL, START, SUBSET, keys, trial


class Rules(TestCase):
    def setUp(self):
        self.pop = Population([[1], [0, 2], [1], []], [0, 2], [1, 0, 1, 0])
        self.state = State([-1]*4, [0]*4, [3, -1, -1, -1])
        self.draws = [[.6]*9 for _ in range(4)]

    def ballot(self, sync, order=range(4), veto=None):
        return publish(self.pop, self.state, {}, 2, sync,
                       (self.draws, order, veto), .02)

    def test_publication(self):
        self.assertEqual(self.ballot(True), [3, 3, -1, -1])
        self.assertEqual(self.ballot(False), [3, 3, 3, -1])
        self.assertEqual(self.ballot(False, reversed(range(4))), [3, 3, -1, -1])
        self.draws[1][8] = .01
        self.assertEqual(self.ballot(False), [3, -1, -1, -1])

    def test_resistance_is_only_for_old_abstainers(self):
        self.assertEqual(self.ballot(False, veto=[0]*4), [3, -1, -1, -1])
        self.assertEqual(self.ballot(False, veto=[.5]*4), [3, 3, 3, -1])

    def test_heterogeneous(self):
        tape = Tape(replace(GRID["heterogeneous"], n=4), START)
        draws, _, _ = tape.round(1)
        draws[:4] = [[.7, .7, .15]+[.7]*6 for _ in range(4)]
        old = State([1, 0, 1, -1], [0, 1, 0, 1], [-1]*4)
        new, _ = transition(self.pop, old, tape, 1)
        self.assertEqual(new.desires, [0, 0, 0, 1])

    def test_permutation_and_random_access(self):
        tape = Tape(GRID["combined"], START)
        tape.round(5)
        self.assertEqual(tape.round(2), Tape(GRID["combined"], START).round(2))
        self.assertEqual(sorted(tape.round(2)[1]), list(range(40)))
        self.assertNotEqual(tape.round(2)[1], tape.round(3)[1])

    def test_vacancy_and_cdf(self):
        old = self.state._replace(models=[1, 0, 1, -1])
        live, repaired = delete(self.pop, old, 1, [.5]*4)
        self.assertEqual(live.links, [[]]*4)
        self.assertEqual(repaired.models, [-1]*4)
        self.assertEqual(choose({3: 1, 2: 3}, .75), 3)

    def test_registered_grid(self):
        self.assertEqual(len(GRID), 15)
        self.assertEqual(len(keys("reference")), FULL)
        for setting in GRID:
            if setting != "reference":
                self.assertEqual(len(keys(setting)), SUBSET)
                self.assertEqual(keys(setting)[-1][1], START+319)
        self.assertEqual(trial(("combined", START)), trial(("combined", START)))

class Decisions(TestCase):
    def test_edges_and_compound(self):
        from .score import classify, verdicts
        self.assertEqual(classify("L84", 60, 20, 21), "supported")
        self.assertEqual(classify("L84", 59, 20, 21), "sparse")
        self.assertEqual(classify("L84", 60, 1, 20), "uncertain")
        self.assertEqual(classify("L86", 60, 5, 7), "uncertain")
        self.assertEqual(classify("L86", 60, 4, 5), "below")
        self.assertEqual(classify("L83", 60, -5, -1), "reversed")
        cells = {k: {"label": "supported"} for k in
                 ("L82", "L83", "L84", "L85_keep", "L85_erase", "L86")}
        self.assertEqual(verdicts(cells)["L85"], "reproduced")
        cells["L85_erase"]["label"] = "sparse"
        self.assertEqual(verdicts(cells)["L85"], "stated")
        cells["L85_keep"]["label"] = "below"
        self.assertEqual(verdicts(cells)["L85"], "refuted")

    def test_intervals(self):
        from .score import interval
        self.assertEqual(interval("L84", [], 2)["label"], "sparse")
        self.assertEqual(interval("L83", [{"L83": 7}]*80, 2)["label"], "uncertain")
        result = interval("L86", [{"L86": 0}]*100, 2)
        self.assertAlmostEqual(result["high"], 400/104)
        self.assertEqual(result["label"], "below")
        data = [{"linear": 10, "squared": 4}, {"linear": 30, "squared": 16}]*50
        result = interval("L82", data, 2)
        self.assertEqual(result["estimate"], 50)
        self.assertAlmostEqual(result["high"], 50+10/(99**.5))
        self.assertIsNone(interval("L82", [{"linear": 0, "squared": 1}], 2)["estimate"])

    def test_id_zero_misses_and_caps(self):
        from .score import effect, identity, outcome
        self.assertEqual(effect(0, 4, 0, 4), 2)
        self.assertEqual(effect(0, 4, 4, None), -1)
        self.assertEqual([identity(*pair) for pair in
                          ((0, 0), (0, 1), (0, None), (None, 0), (None, None))],
                         ["same", "switch", "lost", "gained", "neither"])
        branches = {"linear": {"hit": None, "near": [30, 0]},
                    "squared": {"hit": [1, 1], "near": [1, 1]}}
        row = {"paths": branches, "entry": "miss"}
        self.assertEqual(outcome(row), {"linear": 600, "squared": 0})
        self.assertEqual(outcome(row, True)["linear"], 29)

    def test_saved_evidence(self):
        from .archive import records
        from .score import summarize, verify
        verify()
        totals, rows = summarize(records())
        self.assertEqual(len(rows), FULL+14*SUBSET)
        for result in totals["settings"].values():
            self.assertEqual(sum(result["entry"].values()), result["starts"])
            self.assertEqual(sum(result["selection"].values()), result["entry"]["one"])
            for endpoint in ("standard", "alternative"):
                panel = result[endpoint]
                cells = panel["cells"]
                self.assertEqual(cells["L83"]["n"], result["starts"]-result["entry"]["miss"])
                self.assertEqual(cells["L84"]["n"], result["entry"]["one"])
                self.assertEqual(sum(panel["pairs"].values()), result["selection"]["usable"])
                self.assertEqual(cells["L86"]["n"], result["selection"]["usable"])

    def test_reject_incomplete(self):
        from .archive import records
        from .score import summarize
        first = next(records())
        del first["paths"]["squared"]
        with self.assertRaises(ValueError):
            summarize([first])


class Exploratory(TestCase):
    def test_persistence_requires_the_original_recipient_and_strict_threshold(self):
        from .followup import persists
        votes = [-1, 0, 0, 0, 0, -1, -1]  # Four of five possible votes.
        self.assertFalse(persists(votes, 0))
        votes[5] = 0
        self.assertTrue(persists(votes, 0))
        self.assertFalse(persists(votes, 1))

    def test_ties_caps_and_ten_update_boundary(self):
        from collections import Counter
        from .followup import respite
        totals = Counter()
        for selected, clear in ((None, 91), (1, 11), (None, None), (10, 1)):
            respite({"selected": {"cross": selected}, "clear": {"cross": clear},
                     "random": {"cross": 1}}, totals)
        self.assertEqual(totals, dict(pairs=4, longer=2, shorter=1, tied=1, both_capped=1,
                                     longer_by_ten_or_more=1, shorter_by_ten_or_more=1,
                                     selected_total=209, clear_total=200, random_total=0))

    def test_desire_and_link_must_involve_the_same_holder(self):
        from collections import Counter
        from .followup import possession
        counts = Counter()
        # A wants X but the other desirer follows B, who does not want X.
        old = State([-1, -1, 1, -1], [0, 1, 0, -1], [-1]*4)
        self.assertFalse(possession(old, [0, 1, 0, 1], counts))
        self.assertEqual(counts["no_candidate_with_both"], 1)
        linked = old._replace(models=[-1, -1, 0, -1])
        self.assertFalse(possession(linked, [0, 1, 0, 1], counts))
        self.assertEqual(counts["original_wants_and_is_model"], 1)
        self.assertTrue(possession(old._replace(desires=[1, 1, 0, -1]), [0, 1, 0, 1], counts))

    def test_reference_followups(self):
        from .followup import analyze
        result = analyze()
        self.assertEqual(result["persistence"], dict(triggers=1023, same_removal=18,
                                                    spared=1005, at_deletion=1005, after_one=1004))
        waits = result["respite"]
        for name, total in (("selected", 25216), ("random", 426), ("clear", 25795)):
            self.assertAlmostEqual(waits.pop(name + "_mean"), total/1023)
        self.assertEqual(waits, dict(pairs=1023, longer=330, tied=307, shorter=386,
                                     longer_by_ten_or_more=166, shorter_by_ten_or_more=189,
                                     both_capped=13))
        self.assertEqual(result["possession"], dict(
            eligible=447, original_wants=199, original_wants_and_is_model=117,
            no_candidate_with_both=262, neither_wants=168))
        groups = result["by_initial_desire"]
        for name, n, keep, erase in (("neither_wants", 168, 21, 50.5),
                                    ("at_least_one_wants", 279, 39, 106.5)):
            self.assertEqual(groups[name]["n"], n)
            self.assertAlmostEqual(groups[name]["L85_keep_pp"], 100*keep/n)
            self.assertAlmostEqual(groups[name]["L85_erase_pp"], 100*erase/n)

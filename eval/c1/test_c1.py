"""Hand cases for the transition, design, analytic integration and decisions."""

from fractions import Fraction as Q
import unittest

from .exact import expected, reverse_rates
from .model import (Block, CELLS, GRID, IDS, RULES, SEEDS, Settings, attention, block,
                    choice, decision, perceive, response, reverse, trial)
from .score import INDEX, MARGINS, contrasts, interval, unpack, verdicts


class Decisions(unittest.TestCase):
    def setUp(self):
        self.b = Block((0, 1, 2), (0,)*6, .6, .2, .1)

    def test_physical_order_strict_boundary_and_abstain(self):
        self.assertEqual(choice("A", "C", 2, 2, .125), "C")
        self.assertEqual(choice("A", "C", 2, 2, .25), "-")
        self.assertEqual(response(self.b, 2, 2), "C")
        self.assertEqual(response(self.b._replace(ids=(2, 1, 0)), 2, 2), "A")
        self.assertEqual(reverse(self.b), "C")
        self.assertEqual(reverse(self.b._replace(ids=(2, 1, 0))), "B")

    def test_rank_and_allies(self):
        b = self.b._replace(flags=(1, 1, 0, 1, 0, 0), nominate_b=.1)
        # A has high standing but is B's ally. Weight one again.
        self.assertEqual(decision(b, "O", "goal", "shared", "A", Settings()), "C-C")
        self.assertEqual(decision(b._replace(flags=(1, 1, 0, 0, 0, 0)),
                                  "O", "goal", "shared", "A", Settings()), "C-A")

    def test_focus_precedes_attribution(self):
        for history, focuses in (("goal", "FTDM"), ("skill", "FT"),
                                 ("unrelated", "F"), ("neutral", "")):
            for rule in RULES:
                self.assertEqual(attention(self.b, rule, history, "A", .8),
                                 "A" if rule in focuses else "C")
        self.assertEqual(perceive("M", "outage", "A"), "-")
        self.assertEqual(perceive("D", "outage", "A"), "A")
        self.assertEqual(perceive("D", "blocked", "C"), "-")
        self.assertEqual(perceive("D", "shared", "A"), "-")

    def test_no_direct_guide_bonus_under_memory(self):
        b = self.b._replace(look=.1)
        for access in ("shared", "blocked", "outage"):
            self.assertEqual(decision(b, "M", "goal", access, "A", Settings()),
                             decision(b, "M", "goal", access, "C", Settings()))
        # At a fixed look, only L boosts base support for any guide.
        b = b._replace(nominate_b=.1)
        self.assertEqual(decision(b, "L", "unrelated", "shared", "A", Settings()), "A-A")
        self.assertEqual(decision(b, "L", "unrelated", "shared", "C", Settings()), "A-C")

    def test_matched_example(self):
        self.assertEqual(decision(self.b, "M", "goal", "blocked", "A", Settings()), "AAA")
        self.assertEqual(decision(self.b, "M", "goal", "blocked", "C", Settings()), "C-C")
        self.assertEqual(decision(self.b, "M", "goal", "shared", "A", Settings()), "A--")
        self.assertEqual(decision(self.b, "M", "goal", "shared", "C", Settings()), "C--")

    def test_label_balance_and_reverse(self):
        self.assertEqual(len(CELLS), 108)
        self.assertEqual(len(SEEDS), 12000)
        self.assertEqual(len(GRID), 7)
        self.assertEqual(tuple(block(s).ids for s in SEEDS[:6]), IDS)
        for ids in IDS:
            b = self.b._replace(ids=ids)
            self.assertEqual(reverse(b), reverse(b._replace(look=.99, nominate_b=.01)))
        # The diagnostic record stores A's common vote once for all scenarios.
        self.assertEqual(trial(3)["reverse"], reverse(block(3)))


class Controls(unittest.TestCase):
    def test_reject_missing_and_forbidden_traces(self):
        row = trial(1)["traces"]["reference"]
        unpack(row)
        with self.assertRaises(ValueError):
            unpack(row[:-1])
        with self.assertRaises(ValueError):
            unpack("CA-" + row[3:])
        for cell in (("O", "goal", "shared", "C"), ("M", "neutral", "blocked", "C"),
                     ("F", "goal", "blocked", "A")):
            i = 3*INDEX[cell]+2
            digit = "A" if row[i] == "-" else "-"
            with self.assertRaises(ValueError):
                unpack(row[:i] + digit + row[i+1:])

    def test_interaction_orientation(self):
        y = [0]*len(CELLS)
        for cell in [("M", "goal", "blocked", "A"), ("L", "goal", "shared", "A"),
                     ("T", "skill", "blocked", "C"), ("D", "goal", "outage", "A")]:
            y[INDEX[cell]] = 1
        self.assertEqual(contrasts(y), dict(L88=1, L89=-1, L90=2, L91a=0, L91b=-1, L91c=1))

    def test_integrated_support(self):
        r = reverse_rates()
        self.assertEqual(r["name_B"], r["name_C"])
        for cell in CELLS:
            x = expected(cell, Settings())
            self.assertEqual(x["name_A"]+x["name_C"]+x["abstain"], 1)
            self.assertLessEqual(x["perceive_A"], x["look_A"])
            if cell[1:3] == ("neutral", "shared"):
                self.assertEqual(x["name_A"], r["name_B"])
        for rule in "FTDM":
            x = expected((rule, "goal", "blocked", "A"), Settings())
            self.assertEqual(x["perceive_A"], Q(4, 5))

    def test_interval_and_conjunction(self):
        self.assertEqual(interval("L88", [1]*60, 1, True)["label"], "unresolved")
        self.assertEqual(interval("L88", [0, 1]*60, .5, True)["label"], "supported")
        self.assertEqual(interval("L88", [-1, 0]*60, -.5, True)["label"], "shortfall")
        self.assertEqual(interval("L88", [-1, 1]*60, 0, True)["label"], "unresolved")
        cases = {k: dict(label="supported") for k in MARGINS}
        self.assertEqual(verdicts(cases)["L91"], "reproduced")
        cases["L91c"]["label"] = "unresolved"
        self.assertEqual(verdicts(cases)["L91"], "stated")
        cases["L91b"]["label"] = "shortfall"
        self.assertEqual(verdicts(cases)["L91"], "refuted")


class Evidence(unittest.TestCase):
    def test_structural_dependence(self):
        # M and the three L91 differences all reduce to the same paired draw.
        for seed in range(25):
            for panel in trial(seed)["traces"].values():
                cells = unpack(panel)
                row = contrasts([t[2] == "A" for t in cells])
                for name in ("L91a", "L91b", "L91c"):
                    self.assertEqual(row[name], row["L88"])

    def test_exact_identity_for_memory(self):
        from .exact import integrate
        for settings in GRID.values():
            rates = integrate(settings)
            cells = contrasts([rates[c]["name_A"] for c in CELLS])
            # Integrate only over A and C status and their ties with B.
            # With loss, cancel the common factor two to give abstention weight six.
            delta = Q(0)
            for x in (Q(1, 2), 1, 1, 2):
                for y in (Q(1, 2), 1, 1, 2):
                    boosted = settings.obstacle*x
                    delta += Q(boosted, 6+boosted+y) - Q(x, 6+x+y)
            self.assertEqual(cells["L88"], (2*Q(str(settings.focus))-1)*delta/16)
            for name in ("L91a", "L91b", "L91c"):
                self.assertEqual(cells[name], cells["L88"])

    def test_saved_reference(self):
        import json
        from pathlib import Path
        r = json.loads(Path(__file__).with_name("results.json").read_text())
        self.assertEqual(r["blocks"], 12000)
        self.assertEqual(r["joint_observations_per_setting"], 1296000)
        self.assertEqual(set(r["panels"]), set(GRID))
        self.assertEqual(r["verdicts"], verdicts(r["panels"]["reference"]))
        ref = r["reference"]
        self.assertEqual(sum(ref["reverse"]["counts"].values()), 12000)
        for cell in ref["cells"]:
            y = cell["counts"]
            self.assertEqual(y["name_A"] + y["name_C"] + y["abstain"], 12000)
            self.assertLessEqual(y["perceive_A"], y["look_A"])
        for panel in r["panels"].values():
            self.assertEqual(set(panel), set(MARGINS))
            for name in ("L91a", "L91b", "L91c"):
                self.assertEqual(panel[name], panel["L88"])

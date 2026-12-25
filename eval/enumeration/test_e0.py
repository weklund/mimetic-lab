"""E0 evidence, checked against trajectories and the committed census."""
import csv
import json
from pathlib import Path
import unittest

import networkx as nx

from eval.enumeration import e0
from eval.judge.judge_common import load_series


class TestE0(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graphs = e0.atlas()

    def test_census(self):
        # Regenerate the full maps, including every T1/T2 and no-low check.
        summary, agents = e0.census(self.graphs)
        folder = Path(__file__).parent
        expected = json.loads((folder / "e0-results.json").read_text())
        self.assertEqual(json.loads(json.dumps(summary)), expected)
        with (folder / "e0-agents.csv").open(newline="") as f:
            self.assertEqual(list(csv.DictReader(f)), [
                {k: str(v) for k, v in row.items()} for row in agents
            ])
        self.assertEqual(len(self.graphs), 142)
        self.assertEqual(len(agents), 809)
        for n, graphs, derangements in [(2, 1, 1), (3, 2, 2), (4, 6, 9),
                                        (5, 21, 44), (6, 112, 265)]:
            row = summary["by_n"][n]
            starts = graphs * (n - 1) ** n
            self.assertEqual(row["graphs"], graphs)
            self.assertEqual(row["h1"], row["h2_none"])
            for policy, placements in [("h1", 1), ("h2_one", n)]:
                for group, count in [("all", starts), ("derangements", graphs * derangements)]:
                    cells = row[policy][group]
                    self.assertEqual(cells["total"], count * placements)
                    self.assertEqual(sum(cells[k] for k in
                                         ["single", "split", "two_cycle", "longer_cycle"]),
                                     cells["total"])
                    self.assertGreaterEqual(cells["ever"], cells["single"])
            vertices = [a for a in agents if a["n"] == n]
            gains = sum(a["gains"] for a in vertices)
            losses = sum(a["losses"] for a in vertices)
            hist = row["pivot_multiplicity"]
            self.assertEqual(sum(hist.values()), starts)
            self.assertEqual(sum(k * v for k, v in hist.items()), gains)
            self.assertEqual(row["h2_one"]["all"]["single"],
                             n * row["h1"]["all"]["single"] + gains - losses)
        self.assertTrue(any(r["pivot_multiplicity"][1] for r in summary["by_n"].values()))
        for a in agents:
            if a["degree"] <= 3:
                self.assertEqual(a["gains"] + a["losses"] + a["retargets"], 0)
            if a["gains"]:
                example = tuple(map(int, a["example"]))
                result = e0.case(self.graphs[a["atlas"]], example)
                self.assertIn(a["vertex"], result["pivots"])

    def test_wheel(self):
        graph = nx.cycle_graph([0, 2, 3, 4])
        graph.add_edges_from((1, j) for j in (0, 2, 3, 4))
        start = (1, 2, 3, 0, 0)
        report = e0.case(graph, start)
        self.assertEqual(report["pivots"], [1])
        self.assertEqual(report["h1"]["series"]["top_targets"], [start])
        run = report["h2_one"][1]
        self.assertEqual(run["first_hit"], 2)
        self.assertEqual(run["series"]["top_targets"],
                         [(1, 0, 3, 0, 0), (1, 0, 0, 0, 0), (1, 0, 0, 0, 0)])
        self.assertTrue(e0.certificate(graph, start, 1, 0)["tips"])
        self.assertFalse(e0.certificate(graph, start, 2, 0)["tips"])
        for low in [0, 2, 3, 4]:
            self.assertEqual(report["h2_one"][low]["series"]["top_targets"], [start])

    def test_same_actor_different_outcomes(self):
        graph = self.graphs["G135"]
        self.assertLess(graph.degree(1), graph.degree(2))
        gain = e0.case(graph, (1, 0, 3, 0, 3, 1))
        self.assertEqual(gain["pivots"], [1])
        self.assertEqual(gain["h2_one"][1]["fixed_victims"], (3,))
        self.assertEqual(gain["h2_one"][1]["certificates"], [
            dict(victim=3, blocks=[dict(group=(0, 1), opens=True)], tips=True)
        ])
        loss = e0.case(graph, (1, 0, 3, 0, 3, 0))
        self.assertEqual(loss["h1"]["fixed_victims"], (0,))
        self.assertEqual(loss["h2_one"][1]["period"], 2)
        redirect = e0.case(graph, (1, 3, 3, 0, 0, 0))
        self.assertEqual(redirect["h1"]["fixed_victims"], (3,))
        self.assertEqual(redirect["h2_one"][1]["fixed_victims"], (0,))

    def test_trace_and_limits(self):
        graph = self.graphs["G50"]
        with self.assertRaises(ValueError):
            e0.case(graph, (0, 0, 0, 0, 0))
        report = json.loads(json.dumps(e0.case(graph, (1, 0, 0, 2, 3))))
        self.assertFalse(report["is_official"])
        for trial in [report["h1"], *report["h2_one"]]:
            series, error = load_series(trial, None)
            self.assertIsNone(error)
            self.assertTrue(all(len(values) == trial["steps_completed"] for values in series.values()))
            self.assertEqual(series["t"][0], 0)
        self.assertEqual(report["h2_one"][4]["series"]["modal_agreement"][-1], 4 / 5)
        self.assertEqual(e0.victims((1, 0)), (0, 1))
        self.assertIsNone(e0.certificate(nx.complete_graph(4), (1, 0, 0, 1), 2, 0))

    def test_cycles_and_transients(self):
        # One transient hit, one three-cycle containing a hit, one split fixed point.
        outcomes = e0.classify([1, 1, 3, 4, 2, 3], [(0,), (), (), (2,), (), ()])
        self.assertEqual(outcomes[0], e0.Outcome(1, (), True))
        self.assertEqual(outcomes[1], e0.Outcome(1, (), False))
        self.assertTrue(all(o.category == "longer_cycle" and o.ever for o in outcomes[2:]))

    def test_block_predictions(self):
        # Evaluate the static criterion independently of the successor map on
        # every degree-four candidate through five vertices, across all targets.
        positives = 0
        for graph in self.graphs.values():
            if len(graph) != 5 or max(dict(graph.degree).values()) < 4:
                continue
            states = e0.domain(5)[0]
            for i, base, changed in e0.paired(graph):
                if graph.degree(i) < 4:
                    continue
                for j, state in enumerate(states):
                    for v in graph:
                        prediction = e0.certificate(graph, state, i, v)
                        if prediction is None:
                            continue
                        self.assertEqual(prediction["tips"],
                                         v in changed[j].fixed_victims and
                                         v not in base[j].fixed_victims,
                                         (graph.name, state, i, v))
                        positives += prediction["tips"]
        self.assertGreater(positives, 0)


if __name__ == "__main__":
    unittest.main()

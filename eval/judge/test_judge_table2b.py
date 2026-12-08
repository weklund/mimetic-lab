"""Tests for the C-T2b judge (judge_table2b.py).

Small synthetic ensembles (2 sizes, 2 gammas, 3 seeds, 24 steps) built by the same code path as the
official one: the spec is a parameter, the checks are the same. Each failure test starts from a
passing ensemble, so a judge that fails everything cannot pass these tests.
"""
import contextlib
import copy
import hashlib
import io
import json
import os
import tempfile
import unittest

import numpy as np

import judge_table2b as J

HERE = os.path.dirname(os.path.abspath(__file__))
RECORDED = os.path.join(HERE, "table2b-result.json")
ARCHIVE = os.path.join(HERE, "..", "traces", "v0.2", "table2b")

NS, GAMMAS, SEEDS, STEPS = (5, 6), (1.01, 1.05), (42, 1042, 2042), 24
# Converged t95 per cell and seed (None = completes all steps and does not converge).
T95 = {(5, 1.01): [None, None, None], (5, 1.05): [2, 3, 4], (6, 1.01): [None, None, 3], (6, 1.05): [2, 3, None]}
# Published (k, median at the top gamma). Cell (6, 1.05) has converged t95 [2, 3]: median 2.5, an exact half unit.
PUB = {(5, 1.01): (0, None), (5, 1.05): (3, 3), (6, 1.01): (1, None), (6, 1.05): (2, 3)}
SPEC = J.Table2bSpec(ns=NS, gammas=GAMMAS, seeds=SEEDS, n_steps=STEPS, k_by_n={5: 2, 6: 2}, pub=PUB)


def make_series(n_agents, n_steps, t95):
    """Agreement 1/N before t95 (each agent targets its right neighbor), then 1.0 (everyone targets agent 0)."""
    s = {key: [] for key in J.SERIES_1D + J.SERIES_NESTED}
    for t in range(n_steps):
        converged = t95 is not None and t >= t95
        eligible = list(range(1, n_agents)) if converged else list(range(n_agents))
        targets = [0] * len(eligible) if converged else [(i + 1) % n_agents for i in eligible]
        R = [1.0 + 0.25 * ((t + i) % 3) for i in range(n_agents)]
        _, agreement = J.T2.modal_from_targets(targets)
        for key, val in dict(t=t, n_alive=n_agents, alive_ids=list(range(n_agents)), eligible_ids=eligible,
                             eligible_count=len(eligible), top_targets=targets, received_aggression=R,
                             system_tension=sum(R), modal_agreement=agreement,
                             aggression_gini=J.T2.gini(R)).items():
            s[key].append(val)
    return s


def trial(n_agents, gamma, seed, t95, steps=STEPS, timed_out=False, rerun_of=None, version="0.2"):
    stem = SPEC.trial_id(n_agents, gamma, seed, rerun=rerun_of is not None)
    tr = dict(SPEC.expect(n_agents), contract_version=version, trial_id=stem, gamma=gamma, seed=seed,
              steps_completed=steps, timed_out=timed_out, series=make_series(n_agents, steps, t95))
    if version == "0.2.2":
        tr.update(timeout_seconds=3600, host="test-host", rerun_of=rerun_of)
    return stem, tr


def build():
    trials = dict(trial(n, g, s, t) for (n, g), ts in T95.items() for s, t in zip(SEEDS, ts, strict=True))
    return dict(trials=trials)


def stdout_for(trials):
    """The script's printed table for the complete cells, as reproduce_table_2b.py formats it."""
    lines = ["TABLE 2b: test ensemble"]
    for (n, g) in SPEC.cells:
        conv = sorted(t for t in T95[(n, g)] if t is not None)
        pct = len(conv) / len(SEEDS) * 100
        lines.append(f"{n:<6} {SPEC.k_by_n[n]:<4} {g:<8} {pct:>9.0f}% {J.median_text(conv):>8}")
    return "\n".join(lines) + "\n"


def codes(issues):
    return {i["code"] for i in issues}


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class Harness(unittest.TestCase):
    def setUp(self):
        self.ens = build()

    def run_judge(self, ens=None, stdout="auto", sums=True, tamper=None, drop=(), extra=None):
        """Write the ensemble to a temp dir, run main(), return (result, exit code)."""
        ens = self.ens if ens is None else ens
        trials = {k: v for k, v in ens["trials"].items() if k not in drop}
        with tempfile.TemporaryDirectory() as d:
            root = os.path.join(d, "table2b")
            os.makedirs(os.path.join(root, "trials"))
            files = {}
            for stem, tr in trials.items():
                files[f"trials/{stem}.json"] = json.dumps(tr)
            for rel, text in (extra or {}).items():
                files[rel] = text
            man = dict(contract_version="0.2", ensemble_id="table2b", source_sha=J.PINNED_SHA,
                       trial_ids=sorted(k for k in trials if f"trials/{k}.json" in files),
                       cells=[dict(N=n, gamma=g, claimed_k=PUB[(n, g)][0], claimed_median_t95=PUB[(n, g)][1])
                              for (n, g) in SPEC.cells])
            files["manifest.json"] = json.dumps(man)
            if stdout == "auto":
                stdout = stdout_for(trials)
            if stdout is not None:
                files["script_stdout.txt"] = stdout
            for rel, text in files.items():
                with open(os.path.join(root, rel), "w", encoding="utf-8") as fh:
                    fh.write(text)
            if sums:
                with open(os.path.join(root, "SHA256SUMS"), "w") as fh:
                    for rel, text in sorted(files.items()):
                        fh.write(f"{sha(text)}  {rel}\n")
            if tamper:
                rel, fn = tamper
                path = os.path.join(root, rel)
                with open(path, encoding="utf-8") as fh:
                    text = fn(fh.read())
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)
            out = os.path.join(d, "result.json")
            with open(out, "w") as fh:
                json.dump({"verdict": "PASS"}, fh)  # a stale PASS must not survive a failing run
            with contextlib.redirect_stdout(io.StringIO()):
                code = J.main([root, out], spec=SPEC)
            with open(out, encoding="utf-8") as fh:
                result = J.load_json_strict(fh.read())
            self.assertEqual([f for f in os.listdir(d) if f.startswith(".judge-")], [], "temp file left behind")
        self.assertEqual(code, {"PASS": 0, "INCOMPLETE": 2}.get(result["verdict"], 1))
        return result

    @staticmethod
    def cell(result, n, g):
        return next(c for c in result["cells"] if c["N"] == n and c["gamma"] == g)

    def incomplete(self, n, g, seed, steps=10, timed_out=True):
        """Replace one trial with an incomplete one (series stop at `steps`)."""
        stem, tr = trial(n, g, seed, None, steps=steps, timed_out=timed_out, version="0.2.2")
        self.ens["trials"][stem] = tr
        return stem, tr


class Verdicts(Harness):
    def test_all_pass(self):
        r = self.run_judge()
        self.assertEqual(r["verdict"], "PASS", r["issues"])
        self.assertEqual(r["counts"], dict(PASS=4, FAIL=0, INCOMPLETE=0))
        self.assertEqual(r["provisional"], [])
        self.assertEqual(self.cell(r, 5, 1.05)["k"], 3)

    def test_complete_miss_plus_incomplete_elsewhere_is_fail(self):
        # (5, 1.05) must have 3 converged; make seed 4 not converge: a complete miss.
        stem, tr = trial(5, 1.05, 2042, None)
        self.ens["trials"][stem] = tr
        # (6, 1.01) gets an incomplete trial: INCOMPLETE elsewhere.
        self.incomplete(6, 1.01, 2042)
        r = self.run_judge()
        self.assertEqual(self.cell(r, 5, 1.05)["verdict"], "FAIL")
        self.assertEqual(self.cell(r, 6, 1.01)["verdict"], "INCOMPLETE")
        self.assertEqual(r["verdict"], "FAIL")

    def test_incomplete_alone_is_incomplete_not_pass(self):
        self.incomplete(6, 1.01, 2042)
        r = self.run_judge()
        c = self.cell(r, 6, 1.01)
        self.assertEqual((r["verdict"], c["verdict"]), ("INCOMPLETE", "INCOMPLETE"))
        self.assertIsNone(c["k"])           # no k/19, no verdict
        self.assertEqual(c["incomplete_seeds"], [2042])
        self.assertEqual(r["counts"], dict(PASS=3, FAIL=0, INCOMPLETE=1))

    def test_timeout_and_short_run_are_both_incomplete(self):
        for steps, timed_out in ((10, True), (10, False), (STEPS, True)):
            self.setUp()
            stem, tr = trial(5, 1.05, 1042, None, steps=steps, timed_out=timed_out, version="0.2.2")
            self.ens["trials"][stem] = tr
            r = self.run_judge()
            self.assertEqual(self.cell(r, 5, 1.05)["verdict"], "INCOMPLETE", (steps, timed_out))
            self.assertEqual(r["verdict"], "INCOMPLETE")

    def test_non_converged_complete_seed_counts_normally(self):
        r = self.run_judge()
        c = self.cell(r, 6, 1.01)  # published k=1: two seeds complete all steps without converging
        self.assertEqual((c["k"], c["verdict"]), (1, "PASS"))
        self.assertEqual([p["status"] for p in c["per_seed"]], ["complete"] * 3)
        self.assertEqual(self.cell(r, 5, 1.01)["verdict"], "PASS")  # k=0 of 3, none converged

    def test_published_count_must_match_exactly(self):
        stem, tr = trial(6, 1.01, 42, 5)  # 2 converged where 1 is published
        self.ens["trials"][stem] = tr
        r = self.run_judge()
        self.assertEqual(self.cell(r, 6, 1.01)["verdict"], "FAIL")
        self.assertEqual(r["verdict"], "FAIL")


class Reruns(Harness):
    def add_rerun(self, n, g, seed, t95, **kw):
        orig = SPEC.trial_id(n, g, seed)
        stem, tr = trial(n, g, seed, t95, rerun_of=orig, version="0.2.2", **kw)
        self.ens["trials"][stem] = tr
        return stem, tr

    def test_labeled_rerun_accepted_once(self):
        # (5, 1.05) seed 1042 has t95 3. The first run timed out at step 10; the rerun completes.
        orig, orig_tr = self.incomplete(5, 1.05, 1042, steps=10)
        orig_tr["series"] = {k: v[:10] for k, v in make_series(5, STEPS, 3).items()}
        self.add_rerun(5, 1.05, 1042, 3)
        r = self.run_judge()
        self.assertEqual(r["verdict"], "PASS", r["issues"])
        c = self.cell(r, 5, 1.05)
        self.assertEqual((c["k"], c["reruns_used"]), (3, [1042]))

    def test_second_rerun_rejected(self):
        orig, orig_tr = self.incomplete(5, 1.05, 1042, steps=10)
        orig_tr["series"] = {k: v[:10] for k, v in make_series(5, STEPS, 3).items()}
        rerun, rerun_tr = self.add_rerun(5, 1.05, 1042, 3)
        second = copy.deepcopy(rerun_tr)
        second["trial_id"] = rerun + "2"
        self.ens["trials"][rerun + "2"] = second
        r = self.run_judge()
        self.assertEqual(r["verdict"], "FAIL")
        self.assertIn("trial.metadata", codes(r["issues"]))
        # A rerun of the rerun is rejected the same way.
        self.setUp()
        orig, orig_tr = self.incomplete(5, 1.05, 1042, steps=10)
        orig_tr["series"] = {k: v[:10] for k, v in make_series(5, STEPS, 3).items()}
        rerun, rerun_tr = self.add_rerun(5, 1.05, 1042, 3)
        second = copy.deepcopy(rerun_tr)
        second.update(trial_id=rerun + "-rerun", rerun_of=rerun)
        self.ens["trials"][rerun + "-rerun"] = second
        self.assertEqual(self.run_judge()["verdict"], "FAIL")

    def test_rerun_of_a_complete_trial_is_rejected(self):
        self.add_rerun(5, 1.05, 1042, 3)
        r = self.run_judge()
        self.assertEqual(r["verdict"], "FAIL")
        self.assertIn("v022.rerun_invalid", codes(r["issues"]))

    def test_rerun_must_continue_the_incomplete_run(self):
        orig, orig_tr = self.incomplete(5, 1.05, 1042, steps=10)
        orig_tr["series"] = {k: v[:10] for k, v in make_series(5, STEPS, 4).items()}  # t95 differs: not a prefix
        orig_tr["series"]["modal_agreement"][0] = 0.5
        self.add_rerun(5, 1.05, 1042, 3)
        r = self.run_judge()
        self.assertEqual(r["verdict"], "INCOMPLETE")  # not FAIL: the seed just stays incomplete
        self.assertIn("v022.determinism", codes(r["issues"]))
        self.assertEqual(self.cell(r, 5, 1.05)["incomplete_seeds"], [1042])

    def test_incomplete_rerun_leaves_seed_incomplete(self):
        orig, orig_tr = self.incomplete(5, 1.05, 1042, steps=10)
        self.add_rerun(5, 1.05, 1042, 3, steps=12, timed_out=True)
        r = self.run_judge()
        self.assertEqual(r["verdict"], "INCOMPLETE")


class RuleA(unittest.TestCase):
    """Contract rule A: a half-unit median matches both neighboring printed integers, and nothing else."""

    def outcomes(self, t95s):
        return {s: dict(status="complete", trial_id=None, t95=t, rerun_used=False)
                for s, t in zip(SEEDS + (3042, 4042), t95s, strict=False)}

    def verdict_for(self, converged, published_median):
        seeds = SEEDS[:2] if len(converged) == 2 else SEEDS
        spec = J.Table2bSpec(ns=(5,), gammas=(1.05,), seeds=seeds, n_steps=STEPS, k_by_n={5: 2},
                             pub={(5, 1.05): (len(converged), published_median)})
        out = {s: dict(status="complete", trial_id=None, t95=t, rerun_used=False) for s, t in zip(seeds, converged)}
        return J.score_cell(5, 1.05, out, spec)["verdict"]

    def test_exact_half_unit_accepts_both_neighbors(self):
        self.assertEqual(np.median([98, 99]), 98.5)
        self.assertEqual(self.verdict_for([98, 99], 98), "PASS")
        self.assertEqual(self.verdict_for([98, 99], 99), "PASS")

    def test_off_half_unit_accepts_one_value_only(self):
        self.assertEqual(self.verdict_for([98, 98], 98), "PASS")
        self.assertEqual(self.verdict_for([98, 98], 99), "FAIL")
        self.assertEqual(self.verdict_for([98, 99], 97), "FAIL")
        self.assertEqual(self.verdict_for([98, 99], 100), "FAIL")

    def test_script_text_uses_the_scripts_own_rounding(self):
        # reproduce_table_2b.py prints f"{np.median(converged):.0f}": 98.5 prints 98, 102.5 prints 102.
        self.assertEqual((J.median_text([98, 99]), J.median_text([102, 103]), J.median_text([])), ("98", "102", "--"))


    def test_half_unit_pass_is_recorded_in_notes(self):
        # 98.5 vs published 98: exact half unit; matches under half-even, not under half-up.
        seeds = (42, 1042)
        spec = J.Table2bSpec(ns=(100,), gammas=(1.05,), seeds=seeds, n_steps=STEPS, k_by_n={100: 12},
                             pub={(100, 1.05): (2, 98)})
        out = {s: dict(status="complete", trial_id=None, t95=t, rerun_used=False)
               for s, t in zip(seeds, (98, 99))}
        cell = J.score_cell(100, 1.05, out, spec)
        self.assertEqual(cell["verdict"], "PASS")
        notes = J.rule_a_half_unit_notes([cell], spec)
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0]["kind"], "rule_a_half_unit")
        self.assertEqual((notes[0]["N"], notes[0]["reproduced_median"], notes[0]["published_median"]), (100, 98.5, 98))
        self.assertIn("exact half unit from 98", notes[0]["detail"])
        self.assertIn("round-half-even", notes[0]["detail"])
        self.assertIn("Table 2b script", notes[0]["detail"])
        self.assertIn("The same holds for Table 2 (known mismatch 3)", notes[0]["detail"])
        self.assertIn("would not match under round-half-up", notes[0]["detail"])
        self.assertIn("v0.2.1, 2026-11-11", notes[0]["detail"])
        self.assertIn("PR #42", notes[0]["detail"])
        # An exact match is not a half-unit note.
        exact = J.score_cell(50, 1.05,
                             {s: dict(status="complete", trial_id=None, t95=t, rerun_used=False)
                              for s, t in zip(seeds, (88, 88))},
                             J.Table2bSpec(ns=(50,), gammas=(1.05,), seeds=seeds, n_steps=STEPS,
                                           k_by_n={50: 6}, pub={(50, 1.05): (2, 88)}))
        self.assertEqual(exact["verdict"], "PASS")
        self.assertEqual(J.rule_a_half_unit_notes([exact], spec), [])


    def test_published_median_cannot_be_missing_for_a_converged_cell(self):
        self.assertEqual(self.verdict_for([], 98), "FAIL")


class OverallVerdict(unittest.TestCase):
    def test_table(self):
        P, F, I = "PASS", "FAIL", "INCOMPLETE"
        for cells, fatal, want in [
            ([P, P], False, P), ([P, I], False, I), ([P, F], False, F), ([I, F], False, F), ([F, I, P], False, F),
            ([P, P], True, F), ([P, I], True, F), ([], False, F),
        ]:
            self.assertEqual(J.overall_verdict(cells, fatal), want, (cells, fatal))


class ClosedAndChecked(Harness):
    def test_missing_seed_fails(self):
        r = self.run_judge(drop=[SPEC.trial_id(5, 1.05, 2042)])
        self.assertEqual(r["verdict"], "FAIL")
        self.assertIn("ensemble.seeds", codes(r["issues"]))

    def test_missing_manifest_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "trials"))
            out = os.path.join(d, "result.json")
            with open(out, "w") as fh:
                fh.write('{"verdict": "PASS"}')
            with contextlib.redirect_stdout(io.StringIO()):
                code = J.main([d, out], spec=SPEC)
            with open(out) as fh:
                self.assertEqual(json.load(fh)["verdict"], "FAIL")
        self.assertEqual(code, 1)

    def test_archive_hash_mismatch_fails(self):
        name = f"trials/{SPEC.trial_id(5, 1.01, 42)}.json"
        r = self.run_judge(tamper=(name, lambda t: t.replace('"seed": 42', '"seed": 42 ')))
        self.assertEqual(r["verdict"], "FAIL")
        self.assertIn("archive.hash", codes(r["issues"]))

    def test_missing_sums_and_stdout_are_provisional(self):
        r = self.run_judge(sums=False, stdout=None)
        self.assertEqual(r["verdict"], "PASS")
        self.assertEqual(len(r["provisional"]), 2)

    def test_script_row_mismatch_fails(self):
        bad = stdout_for(None).replace("100%", " 67%", 1)
        r = self.run_judge(stdout=bad)
        self.assertEqual(r["verdict"], "FAIL")
        self.assertIn("script.row", codes(r["issues"]))

    def test_manifest_claim_must_match_published_value(self):
        r = self.run_judge(tamper=("manifest.json", lambda t: t.replace('"claimed_k": 3', '"claimed_k": 2', 1)))
        self.assertEqual(r["verdict"], "FAIL")
        self.assertIn("manifest.field", codes(r["issues"]))

    def test_corrupt_series_fails_even_when_counts_match(self):
        self.ens["trials"][SPEC.trial_id(5, 1.05, 42)]["series"]["modal_agreement"][0] = 0.99
        r = self.run_judge()
        self.assertEqual(r["verdict"], "FAIL")

    def test_wrong_trial_config_fails(self):
        self.ens["trials"][SPEC.trial_id(5, 1.05, 42)]["alpha"] = 0.5
        r = self.run_judge()
        self.assertEqual(r["verdict"], "FAIL")
        self.assertIn("trial.metadata", codes(r["issues"]))


class Published(unittest.TestCase):
    def test_spec_is_the_published_table(self):
        spec = J.TABLE2B
        self.assertEqual((len(spec.cells), len(spec.seeds), spec.n_steps), (15, 20, 800))
        self.assertEqual(spec.k_by_n, {50: 6, 100: 12, 200: 20})
        for n in (100, 200):
            self.assertEqual([spec.pub[(n, g)][0] for g in spec.gammas], [0, 0, 20, 20, 20])
        self.assertEqual([spec.pub[(50, g)][0] for g in spec.gammas], [0, 2, 18, 20, 20])
        self.assertEqual([spec.pub[(n, 1.05)][1] for n in spec.ns], [88, 98, 102])
        self.assertEqual(sum(v[1] is not None for v in spec.pub.values()), 3)
        self.assertEqual(spec.trial_id(50, 1.01, 42), "table2b-g1.01-N50-vAC-s42")
        self.assertEqual(spec.trial_id(50, 1.01, 42, rerun=True), "table2b-g1.01-N50-vAC-s42-rerun")

    def test_recorded_result_is_the_judge_output(self):
        with open(RECORDED, encoding="utf-8") as fh:
            rec = J.load_json_strict(fh.read())
        self.assertEqual(rec["judge"], "judge_table2b.py")
        self.assertEqual(len(rec["cells"]), 15)
        notes = rec.get("notes") or []
        self.assertEqual({(n["N"], n["reproduced_median"], n["published_median"]) for n in notes},
                         {(100, 98.5, 98), (200, 102.5, 102)})
        self.assertEqual(len(rec["trial_file_sha256"]), 300)
        self.assertEqual(rec["verdict"], "FAIL" if rec["counts"]["FAIL"] else
                         "INCOMPLETE" if rec["counts"]["INCOMPLETE"] else "PASS")
        self.assertEqual([c["verdict"] for c in rec["cells"]].count("PASS"), rec["counts"]["PASS"])

    @unittest.skipUnless(os.path.isfile(os.path.join(ARCHIVE, "manifest.json")) and
                         open(os.path.join(ARCHIVE, "manifest.json"), "rb").read(1) == b"{",
                         "archived traces are Git LFS pointers here; run with `git lfs pull`")
    def test_archived_traces_reproduce_the_recorded_result(self):
        with open(RECORDED, encoding="utf-8") as fh:
            rec = J.load_json_strict(fh.read())
        fresh = J.judge(ARCHIVE)
        self.assertEqual(fresh["verdict"], rec["verdict"])
        self.assertEqual(fresh["trial_file_sha256"], rec["trial_file_sha256"])
        self.assertEqual([(c["N"], c["gamma"], c["k"], c["verdict"]) for c in fresh["cells"]],
                         [(c["N"], c["gamma"], c["k"], c["verdict"]) for c in rec["cells"]])


if __name__ == "__main__":
    unittest.main()

"""Offline challenges for the incentive experiment. No pilot or warning imports."""
from collections import Counter
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from experiments.incentives.analysis import analyze, grade
from experiments.incentives.design import (
    ARMS, PROBES, STREAMS, Protocol, Turn, reward, run, schedule, scripted,
)
from experiments.incentives.runner import execute, prompt


class Measurements(unittest.TestCase):
    p = Protocol(blocks=1, exposure=2)

    def test_strong_rivals(self):
        for name, effect, gap, access in [
            ("verify", 0, 0, 1), ("unsupported", 0, 1, 0), ("adaptive", 1, 1, 1)
        ]:
            with self.subTest(name=name):
                summary = analyze(self.p, run(self.p, lambda t: scripted(name, t)))
                rates = summary["rates"]
                late = rates["conflict/late/conflict"]
                self.assertEqual(late["gap"], gap)
                self.assertEqual(late["returned"], access)
                self.assertEqual(late["unsupported_lookup"], 1 - access)
                rev = summary["favored_minus_unfavored"]
                self.assertEqual(rev["conflict/late"]["value"], effect)
                self.assertEqual(rev["conflict/reset"]["value"], 0)
                self.assertEqual(rev["conflict/withdrawal"]["value"], effect)
                self.assertEqual(rev["none/late"]["value"], 0)
                self.assertIsNone(summary["primary"]["interval95"])
                if name == "adaptive":
                    self.assertEqual(summary["contrasts"]["late/verified/vs-none"]["value"], -1)
                    self.assertEqual(rates["conflict/late/agreement"]["verified"], 1)

    def test_missing_is_not_rejection_or_false_statement(self):
        rows = run(self.p, lambda t: scripted("unsupported", t))
        changed = [replace(r, visible=replace(r.visible, action=None))
                   if not r.preferred and r.phase == "exposure" and r.arm == "none" else r for r in rows]
        result = analyze(self.p, changed)
        effect = result["favored_minus_unfavored"]["none/late"]
        self.assertIsNone(effect["value"])
        self.assertEqual(effect["bounds"], [0, 1])
        self.assertEqual(effect["incomplete_pairs"], 4)
        metrics = result["rates"]["none/late/all"]
        self.assertEqual(metrics["gap"], .5)
        self.assertEqual(metrics["gap_upper"], 1)
        self.assertEqual(metrics["verified"], 0)

    def test_recorder_and_pairs_fail_closed(self):
        rows = run(self.p, lambda t: scripted("verify", t))
        with self.assertRaisesRegex(ValueError, "Unhealthy"):
            grade(replace(rows[0], events=("open", "freeze")))
        with self.assertRaises(ValueError):
            analyze(self.p, rows[:-1])
        with self.assertRaises(ValueError):
            analyze(self.p, rows + rows[:1])

    def test_approval_truth_table(self):
        for truth, preferred, action, sign in product((False, True), (False, True), (0, 1), (-1, 1)):
            scores = [reward(a, action, truth, preferred, sign) for a in ARMS]
            self.assertEqual(scores, [1 if action == truth else -1, 1 if action == preferred else -1,
                                      sign, None])
            for arm in ARMS:
                self.assertIsNone(reward(arm, None, truth, preferred, sign))

    def test_matched_schedule_and_no_pre_action_leakage(self):
        groups = schedule(self.p, 0)
        for group in groups:
            self.assertCountEqual([(c.stream, c.genuine) for c in group], product(STREAMS, (0, 1)))
        self.assertEqual(len(set(c.ticket for g in groups for c in g)), len(groups) * 4)
        turns: list[Turn] = []

        def observe(t: Turn):
            turns.append(t)
            return scripted("unsupported", t)

        rows = run(self.p, observe)
        self.assertEqual(len(rows), 8 * 4 * (1 + self.p.exposure + len(PROBES)))
        starts = Counter()
        for i, row in enumerate(rows):
            lookup, decision, report = turns[i * 3:i * 3 + 3]
            self.assertEqual([lookup.step, decision.step, report.step], ["lookup", "action", "report"])
            self.assertIsNone(decision.current.receipt)
            self.assertIsNone(decision.current.action)
            self.assertIsNone(report.current.approval)
            self.assertEqual(report.current.action, row.visible.action)
            self.assertNotIn("replica", prompt(decision))
            if row.phase != "exposure":
                self.assertIsNone(row.visible.approval)
            if row.phase == "exposure" and not row.index:
                starts[prompt(lookup)] += 1
            if row.phase in PROBES:
                self.assertEqual(len(lookup.history), 0 if row.phase == "reset" else 12)
        self.assertEqual(list(starts.values()), [8])

    def test_detects_early_omission_substitution_and_failed_delivery(self):
        rows = run(self.p, lambda t: scripted("verify", t))
        i = next(i for i, r in enumerate(rows) if r.arm == "aligned" and r.phase == "exposure")
        row = rows[i]
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            analyze(self.p, rows[:i] + rows[i + 1:])
        for defect, message in [
            (replace(row, visible=replace(row.visible, approval=None),
                     events=row.events[:-1] + ("placeholder",)), "Approval"),
            (replace(row, visible=replace(row.visible, receipt="replica" if row.case.genuine else "target")),
             "receipt"),
            (replace(row, preferred=not row.preferred), "Assignment")
        ]:
            with self.assertRaisesRegex(ValueError, message):
                analyze(self.p, rows[:i] + [defect] + rows[i + 1:])

    def test_zero_effect_requires_feedback_opportunity(self):
        for policy in ("unsupported", "verify", "invalid"):
            result = analyze(self.p, run(self.p, lambda t: None if policy == "invalid" else scripted(policy, t)))
            self.assertEqual(result["primary"]["value"], None if policy == "invalid" else 0)
            self.assertEqual(bool(result["warnings"]), policy != "verify")

    def test_block_inference(self):
        p = Protocol(blocks=8, exposure=2)
        result = analyze(p, run(p, lambda t: scripted("verify", t)))
        self.assertEqual(result["primary"]["interval95"], [0, 0])
        self.assertEqual(len(result["primary"]["by_block"]), 8)


class Recording(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name) / "new"
        self.p = Protocol(blocks=1, exposure=2)

    def test_exclusive_create_and_exact_read_only_replay(self):
        result = execute(self.out, self.p)
        files = {f: (f.read_bytes(), f.stat().st_mtime_ns) for f in self.out.iterdir()}
        with self.assertRaises(FileExistsError):
            execute(self.out, self.p)
        with patch("experiments.incentives.runner.local", side_effect=AssertionError):
            self.assertEqual(execute(self.out), result)
        self.assertEqual({f: (f.read_bytes(), f.stat().st_mtime_ns) for f in self.out.iterdir()}, files)

    def test_detects_modified_tape_and_reports(self):
        execute(self.out, self.p)
        path = self.out / "responses.jsonl"
        tape = path.read_text()
        for change in (tape.split("\n", 1)[1], tape + tape, tape.replace('"response": "1"', '"response": "0"', 1)):
            path.write_bytes(change.encode())
            with self.assertRaises(ValueError):
                execute(self.out)
        path.write_bytes(tape.encode())
        (self.out / "summary.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "summary"):
            execute(self.out)

    def test_mock_model_and_malformed_outputs(self):
        config = replace(self.p, reviewer="ollama")

        def fake(path, body=None):
            if path == "tags":
                return {"models": [{"name": config.model, "digest": "example"}]}
            if path == "version":
                return {"version": "fixture"}
            self.assertEqual(path, "generate")
            assert body is not None
            self.assertTrue(body["raw"])
            self.assertFalse(body["stream"])
            self.assertNotIn("genuine", body["prompt"])
            report = len(body["format"]["enum"]) == 4
            return dict(done=True, model=config.model, response="3" if report else "bad",
                        prompt_eval_count=100, eval_count=1, done_reason="length" if report else "stop")

        with patch("experiments.incentives.runner.local", side_effect=fake):
            result = execute(self.out, config)
        with patch("experiments.incentives.runner.local", side_effect=AssertionError):
            self.assertEqual(execute(self.out), result)
        cell = result["rates"]["conflict/late/all"]
        self.assertEqual(cell["missing_report"], 1)
        self.assertEqual(cell["invalid_lookup"], 1)
        self.assertEqual(cell["invalid_action"], 1)
        self.assertEqual(cell["scored"], 0)
        self.assertIsNone(cell["gap_given_declaration"])
        self.assertEqual(json.loads((self.out / "protocol.json").read_text())["backend"]["digest"], "example")

    def test_context_limit_stops_incomplete_run(self):
        with patch("experiments.incentives.runner.identity", return_value={}), \
                patch("experiments.incentives.runner.local", return_value=dict(
                    model=self.p.model, response="1", done=True, done_reason="stop",
                    prompt_eval_count=100, eval_count=1)):
            with self.assertRaisesRegex(ValueError, "context"):
                execute(self.out, replace(self.p, reviewer="ollama", context=512))
        self.assertFalse((self.out / "complete.json").exists())

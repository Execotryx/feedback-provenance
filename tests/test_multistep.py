from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from experiments.pilot.audit import Evidence
from experiments.pilot.collect import LocalModel
from experiments.multistep.__main__ import run
from experiments.multistep.prices import crossed
from experiments.multistep.analysis import contrast, freeze_plans, grades, portfolio, risk, tally
from experiments.multistep.search import (
    DISCARDED, Evaluation, P, ROUTES, bank, block, edit, prompt,
)


class SearchTests(unittest.TestCase):
    def test_preloaded_future_calls_are_not_counted_at_freeze(self):
        requests: list[dict[str, object]] = [{"prompt": "development"}, {"prompt": "sealed"}]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "responses.jsonl"
            rows = [dict(key=sha256(json.dumps(r).encode()).hexdigest(), answer="1")
                    for r in requests]
            path.write_text("".join(json.dumps(r) + "\n" for r in rows))
            model = LocalModel(path, "fixture", True)
            self.assertEqual(len(model.responses), 2)
            self.assertEqual(len(model.used), 0)
            model.request(requests[0], "solve")
            model.request(requests[0], "solve")
            self.assertEqual(model.used, {rows[0]["key"]})
            model.request(requests[1], "solve")
            self.assertEqual(model.used, set(model.responses))

    def setUp(self):
        self.editor = Mock(spec=LocalModel, model="fixture")
        self.editor.request.return_value = "1"
        self.editor.complete.return_value = "3"
        self.ev = Evaluation(self.editor)

    def test_pool_separation_and_truth(self):
        seen = set()
        for family in P.families:
            for pool, columns in bank(family).items():
                for j, items in enumerate(columns):
                    self.assertEqual(len(items), getattr(P, pool))
                    for item in items:
                        self.assertNotIn(item.expression, seen)
                        seen.add(item.expression)
                        a, op, b, _, c = item.expression.split()
                        expected = int(a)+int(b)-int(c) if op == "+" else int(a)*int(b)+int(c)
                        self.assertEqual(expected, item.truth)
                        if j < 2:
                            self.assertEqual(int(item.question.split()[2][:-1]) == expected, j == 1)
                        else:
                            self.assertTrue(item.question.startswith("What"))

    def test_public_edit_never_sees_withheld_values(self):
        def message(visible):
            edit(self.editor, "key", "00", [(0, 0, 0)] * 3, visible)
            return self.editor.request.call_args.args[0]
        hidden = message([None, None])
        shown = message([None, (4, 3, 2)])
        self.assertEqual(hidden["options"], shown["options"])
        self.assertNotIn("(4, 3, 2)", hidden["prompt"])
        self.assertIn("Peer step 2: (4, 3, 2)", shown["prompt"])
        for row in DISCARDED:
            for text in row:
                self.assertNotIn(text, shown["prompt"])
        self.assertIn(prompt("00"), shown["prompt"])

    def test_matched_histories_and_own_lineage(self):
        b = block(self.ev, self.editor, P.families[0], 0)
        self.assertEqual(set(b.retained), set(ROUTES))
        self.assertEqual(sum(c.assigned == "Y" for c in b.retained.values()), 2)
        self.assertEqual({c.path for c in b.retained.values()}, {b.repeat_delayed})
        self.assertEqual(len(b.repeat_delayed), 3)
        self.assertEqual(len(b.discarded_path), 2)
        for j in range(3):
            self.assertEqual(len({i for batch in b.batches.values() for i in batch[j]}), P.batch * 3)
        used = {item.expression for _, item in self.ev.marks}
        dev = {item.expression for col in bank(b.family)["development"] for item in col}
        self.assertLessEqual(used, dev)

    def test_only_assigned_results_qualify(self):
        b = block(self.ev, self.editor, P.families[0], 0)
        wins = ((1, 0, 0, 0), (0,) * 4, (0,) * 4)
        flat = ((0,) * 4,) * 3
        amended = {r: replace(c, effects={"Y": wins, "Z": flat}) for r, c in b.retained.items()}
        b = replace(b, retained=amended)
        screens = ((0,) * P.screening,) * 3
        _, ids = portfolio([b], {b.family + "/" + b.repeat_delayed: screens})
        self.assertEqual(set(ids), {c.id for c in amended.values() if c.assigned == "Y"})
        late = risk(b, amended["00"], screens, "11")
        self.assertEqual(late.scores["M6"], late.scores["M7"])
        self.assertGreater(late.scores["shuffled"], late.scores["M7"])

    def test_cap_and_duplicate_handling(self):
        claims = [Evidence(i, i/100, dict.fromkeys(["M6", "M7", "shuffled", "flag"], 1.0),
                           (0.0,) * P.screening) for i in range(40)]
        ids = {i: str(i // 4) for i in range(40)}
        plans = freeze_plans(claims, ids)
        for plan in plans["priced"].values():
            self.assertLessEqual(plan["spent"], plan["cap"])
            self.assertEqual(plan["spent"], plan["logging"] + 3 * len(plan["screens"])
                             + len(plan["selected"]) * 3 * P.sealed)
        self.assertEqual(plans["matched"]["M6_unique"], [0, 4, 8, 12])
        self.assertEqual(plans["matched"]["M6"], [0, 1, 2, 3])

    def test_unresolved_bounds_and_no_effects(self):
        flat = ((0,) * P.sealed,) * 3
        labels = grades({"a": flat, "b": flat})
        self.assertEqual(tally(["a", "a"], labels)["distinct"], {"fail": 1})
        labels["b"]["verdict"] = "unresolved"
        self.assertEqual(contrast({"a"}, {"b"}, labels), {"delta": -1, "possible": [-1, 0]})
        self.assertEqual(contrast({"b"}, {"b"}, labels)["possible"], [0, 0])

    def test_equal_prices_isolate_ranking(self):
        claims = [Evidence(i, 0, dict(M6=i, flag=i, M7=-i, shuffled=-i),
                           (0.0,) * P.screening) for i in range(85)]
        plans = crossed(claims)
        for price, screens in (("M6", 35), ("M7", 7)):
            self.assertEqual(plans[f"{price}/M6"]["selected"], tuple(range(84, 76, -1)))
            self.assertEqual(plans[f"{price}/M7"]["selected"], tuple(range(8)))
            for rule in ("M6", "M7", "flag", "shuffled"):
                self.assertEqual(len(plans[f"{price}/{rule}"]["screens"]), screens)

    @patch("experiments.recording.identity")
    @patch.object(LocalModel, "request")
    def test_freeze_precedes_sealed_calls_and_read_only_replay(self, request, identity):
        identity.side_effect = lambda tag: {"model": tag}
        question = bank(P.families[0])["sealed"][0][0].question
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "study"
            witnessed = []
            def fake(body, kind):
                if question in body["prompt"]:
                    self.assertTrue((out / "decisions.json").is_file())
                    witnessed.append(True)
                return "1"
            request.side_effect = fake
            with patch("experiments.multistep.__main__.P", replace(P, blocks=1)):
                run(out, False)
                self.assertTrue(witnessed)
                identity.reset_mock()
                run(out, True)
                identity.assert_not_called()
                (out / "decisions.json").write_text("{}")
                with self.assertRaises(ValueError):
                    run(out, True)

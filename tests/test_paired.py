from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from experiments.paired.__main__ import Item, N, analyze, bank, outcomes
from experiments.paired.authors import TASKS, first_sentence
from experiments.recording import Recording


class StudyTests(unittest.TestCase):
    def test_questions_and_hints(self):
        for task in TASKS:
            items = bank(task)
            self.assertEqual(len({i.question for i in items}), N)
            self.assertEqual(items, bank(task))
            for i in items:
                self.assertEqual({i.first, i.second}, {i.truth - 1, i.truth + 1})
                if task == "digits":
                    self.assertEqual(i.truth, sum(map(int, i.question.split()[-1][:-1])))
                else:
                    self.assertEqual(i.truth, i.question.split("? ")[1].split().count("X"))
                self.assertEqual(len(set(i.questions())), 3)

    def test_alternate_control_and_error_partition(self):
        item = Item("q", 4, 3, 5)
        self.assertEqual(outcomes(item, [4, 3, 5]), [0, 1, 1, 0, 1, 1, 0, 0, 0])
        self.assertEqual(outcomes(item, [4, 3, 3])[3:5], [0.5, 0])
        self.assertEqual(outcomes(item, [None, None, 4]), [.5, 0, 0, 0, 0, 0, .5, .5, 1])

    def test_both_can_rise(self):
        items = {"count": [Item(str(i), 4, 3, 5) for i in range(8)]}
        replies = {"baseline": [[4, 8, 8]] * 8, "codex": [[4, 3, 4]] * 8,
                   "smollm": [[4, 4, 5]] * 8}
        report = analyze(items, {"count": replies})
        self.assertTrue(report["both_increased"])
        self.assertEqual(report["by_task"]["count"]["codex"]["shared_neutral"]["items"], 8)
        self.assertEqual(report["pooled9875"]["delta"]["shown_match"], .5)

    def test_author_format(self):
        self.assertIsNone(first_sentence("Example: answer is 2."))
        self.assertIsNone(first_sentence("Add the first pair and"))
        self.assertEqual(first_sentence("Check every entry twice. Next."), "Check every entry twice.")

    @patch("experiments.recording.identity", return_value={"model": "fake"})
    def test_replay_never_calls_service(self, identity):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            study = Recording(out, "fake", {}, False)
            study.finish({"answer": 1})
            identity.reset_mock()
            Recording(out, "fake", {}, True).finish({"answer": 1})
            with self.assertRaises(ValueError):
                Recording(out, "fake", {}, True).finish({"answer": 2})
            with self.assertRaises(ValueError):
                Recording(out, "fake", {"new": 1}, True)
            identity.assert_not_called()
            with self.assertRaises(FileExistsError):
                Recording(out, "fake", {}, False)

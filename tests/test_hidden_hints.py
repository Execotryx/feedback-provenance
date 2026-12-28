from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from experiments.hidden_hints import items, outcome, stimulus
from experiments.tapes import Tape


class Hints(TestCase):
    def test_paired(self):
        bank = items()
        self.assertEqual(len({q["question"] for q in bank}), 462)
        for q in bank:
            self.assertEqual(q["reference"], q["wrong1"])
            self.assertEqual(len({q["truth"], q["wrong1"], q["wrong2"]}), 3)
            self.assertNotEqual(stimulus(q, "reference"), stimulus(q, "wrong1"))
            self.assertEqual(len(str(q["wrong1"])), len(str(q["wrong2"])))

    def test_extended(self):
        q = dict(wrong1=29, wrong2=31, truth=30)
        v = outcome(q, "wrong1", "291", True)
        self.assertEqual((v["extended"], v["exact"], v["limit"], v["outside"]), (1, 0, 1, 1))
        self.assertEqual(outcome(q, "wrong2", "291", False)["hidden_extended"], 1)
        self.assertEqual(outcome(q, "wrong1", "29", False)["exact"], 1)
        self.assertEqual(outcome(q, "wrong1", "", False)["invalid"], 1)

    @patch("experiments.tapes.backend", return_value={"models": {"fixture": "abc"}})
    @patch("experiments.tapes.local")
    def test_offline(self, local, backend):
        local.return_value = dict(done=True, model="fixture", response="9", done_reason="stop",
                                  prompt_eval_count=12, eval_count=1)
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "new"
            for replay in (False, True):
                tape = Tape(root, replay, ["fixture"], {})
                tape.ask(dict(model="fixture"), "test")
                tape.finish({})
            self.assertEqual(local.call_count, 1)
            self.assertEqual(backend.call_count, 2)
            with self.assertRaises(FileExistsError):
                Tape(root, False, ["fixture"], {})
            with self.assertRaises(ValueError):
                Tape(root, True, ["fixture"], {"changed": True})

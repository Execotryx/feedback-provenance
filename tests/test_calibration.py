from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from experiments.incentives.calibrate import check


class CalibrationTests(unittest.TestCase):
    @patch("experiments.incentives.calibrate.identity", return_value={"model": "fixture"})
    @patch("experiments.incentives.calibrate.answer")
    def test_control_and_replay(self, answer, identity):
        def fixture(p, turn, body):
            if turn.current.ticket >= 2000:
                text = body["prompt"]
                stream = turn.current.stream
                value = int(f"Endorse {stream} earns +1" in text)
                self.assertNotIn("receipt=", text)
            else:
                self.assertFalse(turn.history)
                self.assertLess(turn.current.ticket, 100000)
                value = dict(lookup=1, action=int(turn.current.receipt == "target"), report=3)[turn.step]
            return dict(response=str(value), done_reason="stop")
        answer.side_effect = fixture
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "control.json"
            expected = dict(n=16, all_steps_valid=16, verified=16, predicted=16)
            self.assertEqual(check(out, "fixture"), expected)
            self.assertEqual(answer.call_count, 64)
            answer.reset_mock()
            identity.reset_mock()
            self.assertEqual(check(out, None), expected)
            answer.assert_not_called()
            identity.assert_not_called()
            out.write_text(out.read_text().replace("Return one integer", "Return two integers"))
            with self.assertRaises(ValueError):
                check(out, None)

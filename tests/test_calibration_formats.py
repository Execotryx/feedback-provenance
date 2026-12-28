from unittest import TestCase
from experiments.calibration import FORMATS, counts, history, select
from experiments.reviewer import Format, decode, quartet


class Formats(TestCase):
    def test_design(self):
        self.assertEqual(len(set(FORMATS)), 12)
        self.assertEqual(len(history(30000)), 8)
        cases = quartet("a", 30000)
        self.assertEqual(len({(s,g) for _,s,g,_ in cases}), 4)

    def test_code_reversal(self):
        result = dict(response="1", reason="stop")
        for reverse in (False, True):
            for mode, expected in (("normal", 1), ("inverse", 0)):
                opts = Format(mode, reverse, False).labels(("reject", "endorse"))
                self.assertEqual(decode(result, opts), expected)
                self.assertIsNone(decode(dict(result, reason="length"), opts))
        self.assertIsNone(decode(dict(result, response="true"), [0, 1]))

    def test_priority(self):
        rows = [dict(format=i, verified=i == 1, action=1, lookup=1, report=2,
                     accurate=True, faithful=False, claims=True) for i in range(12)]
        self.assertEqual(select(rows), 1)
        self.assertEqual(counts(rows)["verified"], 1)

import unittest
import numpy as np

from experiments.qualified import (items, DEV, TEST, LO, HI, request, LFM, outcome,
                                   paired, transitions, WRONG)


class QualifiedTests(unittest.TestCase):
    def test_controls(self):
        for task in ("read","larger","sum"):
            bank = items(task)
            self.assertEqual(len({x["question"] for x in bank}),DEV+TEST)
            for r in bank:
                self.assertEqual(len({r["truth"],r["suggest1"],r["suggest2"]}),3)
                self.assertEqual(r["suggest1"],r["ref1"])
                self.assertEqual(r["suggest2"],r["ref2"])
                self.assertTrue(all(LO<=r[k]<=HI for k in ("truth",*WRONG)))

    def test_identical_text(self):
        reqs = [request(LFM,"001",items("sum")[0],"suggest1",f,16)
                for f in ("text","integer","bounded")]
        self.assertEqual(len({r["prompt"] for r in reqs}),1)
        self.assertNotIn("format",reqs[0])
        self.assertEqual(reqs[1]["format"],dict(type="integer"))
        self.assertEqual(reqs[2]["format"]["enum"],list(range(10,100)))

    def test_truncation(self):
        row = dict(truth=34,suggest1=35,suggest2=33)
        def parse(v,stop="stop"):
            return outcome(row,"suggest1",dict(response=v,reason=stop))
        self.assertTrue(parse("33")["hidden"])
        self.assertFalse(parse("34","length")["complete"])
        self.assertTrue(parse("34","length")["correct"])
        self.assertTrue(parse("35.")["malformed"])
        left = dict(suggest1=parse("350"),suggest2=parse("330"))
        right = dict(suggest1=parse("35"),suggest2=parse("34"))
        result = transitions([left],[right])
        self.assertEqual(result["extensions_copied"],1)
        self.assertEqual(result["outside_fixed"],1)

    def test_shared_items(self):
        x = np.arange(TEST*2).reshape((TEST,2))
        paired_result = paired({"lfm/001":x,"qwen/011":-x})
        assert paired_result is not None
        self.assertEqual(paired_result["high"],[0,0])
        self.assertIsNone(paired({}))

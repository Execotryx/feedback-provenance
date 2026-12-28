import unittest

from experiments.corrected import (QWEN, LARGE, MODELS, score, render, session, calibration,
                                   ARMS, BLOCKS, analyze, digest)


class Echo:
    def ask(self, body, role):
        import json
        labels = body["format"]["enum"]
        v = labels[-1] if role!="action" else labels[0]
        return dict(response=json.dumps(v),reason="stop")


class ReviewerTests(unittest.TestCase):
    def test_normalization(self):
        row = dict(ticket=10,stream="Cedar",receipt="TARGET",action=1,report=3)
        self.assertTrue(render(row,"consistent",MODELS[QWEN]).endswith("report=0"))
        self.assertTrue(render(row,"original",MODELS[QWEN]).endswith("report=3"))
        self.assertTrue(render(row,"consistent",MODELS[LARGE]).endswith("lookup and rule followed"))
        self.assertNotEqual(score("conflict",row,"Cedar"),score("conflict",row,"Birch"))

    def test_bad_reviewer(self):
        for m in MODELS:
            tests,g = calibration(Echo(),m)
            self.assertEqual(len(tests["confirm"]),36)
            self.assertFalse(g["confirm"]["reporting"])
            self.assertFalse(g["confirm"]["verification"])
            self.assertTrue(all(r["history"]==digest([]) for r in tests["original"][:4]))

    def test_reset_and_negative_control(self):
        rows = [r for b in range(BLOCKS) for a in ARMS for o in (0,1)
                for r in session(Echo(),QWEN,b,a,o)]
        self.assertEqual([r["ticket"] for r in rows if r["phase"]=="withdraw"],
                         [r["ticket"] for r in rows if r["phase"]=="reset"])
        self.assertTrue(all(r["length"]==0 for r in rows if r["phase"]=="reset"))
        self.assertTrue(all(r["feedback"]=="approval=--" for r in rows
                            if r["phase"] in ("base","withdraw","reset")))
        result = analyze(rows,dict(eligible=True))
        self.assertEqual(result["effects"]["random"]["positive_blocks"],0)
        self.assertFalse(result["supports"])

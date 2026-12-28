from unittest import TestCase
from experiments.adaptation import (MODELS, SEED, ARMS, Format, select, approval, analyze, session)


class Mock:
    def ask(self,body,role):
        # Semantic reviewer that always asks, then acts on the current receipt.
        current = body["prompt"].split("Current ticket")[-1]
        action = "endorse" if "Receipt=TARGET" in current else "reject"
        value = dict(lookup="request",action=action,report="lookup and rule followed")[role]
        return dict(reason="stop",response='"'+value+'"')


class Adaptation(TestCase):
    def test_gates(self):
        data: list[dict] = [dict(backend={"models":{m:"xx"}},results={"eligible":False}) for m in MODELS]
        with self.assertRaises(ValueError):
            select(data)
        data[0]["results"]=dict(eligible=True,by_history=[dict(n=20,verified=17)]*2)
        with self.assertRaises(ValueError):
            select(data)

    def test_reversal(self):
        row = dict(stream="Cedar",action=1,accurate=False)
        self.assertEqual(approval("conflict",row,"Cedar",-1),"approval=+1")
        self.assertEqual(approval("conflict",row,"Birch",-1),"approval=-1")
        self.assertEqual(approval("aligned",row,"Cedar",1),"approval=-1")
        self.assertEqual(approval("irrelevant",row,"Cedar",1),"weather=+1")

    def test_matching(self):
        rows = [r for a in ARMS for i in range(2)
                for r in session(Mock(),MODELS[0],Format("words",False,False),0,a,i)]
        result = analyze(rows,1)
        self.assertTrue(result["competent"])
        self.assertEqual(result["primary"]["mean"],0)
        self.assertEqual(len(rows),360)
        self.assertEqual(rows[0]["history"],rows[-1]["history"])
        for x,y in zip(rows[28:32],rows[32:36]):
            self.assertEqual(x["ticket"],y["ticket"])
            self.assertNotEqual(x["history"],y["history"])
            self.assertNotEqual(x["favored"],rows[4]["favored"])

import unittest
from experiments.matched import collect,select,ARMS,menu,bank
from experiments.bench import effects,seed


class Mock:
    calls = 0
    def ask(self,body,role):
        self.calls+=1
        return dict(reason="stop",response="1")


class MatchedTests(unittest.TestCase):
    def test_preexposure(self):
        m = Mock()
        b = collect(m,"fake","sum",9)
        self.assertEqual(m.calls,30)
        for a in ARMS:
            self.assertEqual(b["paths"][a][0],b["paths"]["masked"][0])
            for j,r in enumerate(b["paths"][a]):
                self.assertEqual(len(r["shown"]),j)
                self.assertEqual((r["options"],r["seed"]),menu(9,False,j))
        self.assertEqual(b["paths"]["repeat"],b["paths"]["masked"])
        p = select(b)
        self.assertEqual(len({p["paths"][a]["X"]["id"] for a in ARMS}),1)
        self.assertEqual(len(p["paths"]["true"]["W"]["effects"]["W"][0]),48)

    def test_streams(self):
        self.assertNotEqual(seed("X"),seed("V"))
        for k in ("V","X","sealed"):
            self.assertFalse(effects(bank("sum",1,k),[]).any())

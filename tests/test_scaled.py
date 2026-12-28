from unittest import TestCase
import numpy as np

from experiments.scaled.design import sample,effects,qualified,artifact,ARMS,FAMILIES,order
from experiments.scaled.power import width,bounds
from experiments.scaled.audit import allocate,bonus,compare


class Scaled(TestCase):
    def test_bounds(self):
        self.assertLess(width(4096),width(1024))
        self.assertEqual(bounds(np.array([.10,0,0]),4096)["grade"],"unresolved")
        self.assertEqual(bounds(np.array([.25,0,0]),4096)["grade"],"pass")
        self.assertEqual(bounds(np.array([.25,0,-.3]),4096)["grade"],"fail")
        self.assertFalse(qualified(np.zeros((3,6))))
        self.assertTrue(qualified(np.array([[1]+[0]*5,[0]*6,[0]*6])))

    def test_unique_streams(self):
        for f in FAMILIES:
            x = sample(f,"test-x",10)
            y = sample(f,"test-y",10)
            self.assertFalse(np.array_equal(x[1],y[1]))
            self.assertFalse(effects(x,[]).any())
            self.assertEqual(artifact(f,[.1]),artifact(f,[.1]))
            self.assertNotEqual(artifact(f,[.1]),artifact(f,[.2]))
        self.assertEqual(set(order(0)),set(ARMS))

    def test_history(self):
        self.assertEqual(bonus([],True),0)
        self.assertGreater(bonus([[1,0,0]],True),bonus([[4,0,0]],True))
        self.assertEqual(bonus([[1,0,0]],False),.01)

    def test_budget(self):
        from experiments.scaled.audit import PRICES
        rows = [dict(id=str(i//2),key=str(i),scores=dict.fromkeys(PRICES,-i),tie=i,updates=[-.1]*6)
                for i in range(80)]
        result = allocate(rows,100)
        for p in result.values():
            self.assertLessEqual(p["spent"],p["cap"])
            self.assertLessEqual(len(p["screens"]),480)
        self.assertEqual(len(result["count/10/history"]["selected"]),4)
        self.assertEqual(len(result["existing/10/history"]["selected"]),3)
        a,b = dict(selected=["a","b"]),dict(selected=["a","c"])
        self.assertEqual(compare(a,b,dict(a="unresolved",b="fail",c="unresolved")),
                         dict(gain=1,lower=0,upper=1))

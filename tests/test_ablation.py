import unittest
import numpy as np
from experiments.ablation import buy,queue,weakness,power,PRICES
from experiments.pilot.audit import weakness as prior


class Ablation(unittest.TestCase):
    def test_prefix(self):
        d = np.array([[0,0,0,1,0,0]]*3)
        f = np.zeros((3,32))
        values = weakness(d,f)
        self.assertAlmostEqual(values[0],prior(tuple(tuple(x) for x in d)))
        f[:,15] = 1
        np.testing.assert_array_equal(values[:16],weakness(d,f)[:16])
    def test_price_and_repeats(self):
        rows = [dict(key=str(j//2),block=0,bank="Y",linked=True,count=2,error=.5,shuffled=.1,
                     values=np.arange(33)*-.01) for j in range(200)]
        pool = queue(rows,"all")
        self.assertEqual(len(pool),100)
        for m in PRICES:
            p = buy(pool,m,10)
            self.assertLessEqual(p["spent"],p["cap"])
            self.assertLess(p["screens"],3200)
            self.assertEqual(len(set(p["selected"])),len(p["selected"]))
        actual,constant = (buy(pool,m,10) for m in ("actual","constant"))
        self.assertEqual(actual,constant)
        self.assertEqual(power(actual,constant)["discordant_per_arm"],0)
        self.assertEqual(queue(rows,"unrelated"),[])

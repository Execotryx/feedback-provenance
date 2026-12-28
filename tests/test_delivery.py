import unittest
from collections import Counter
from experiments.delivery import cases,visible,truth,public_rule,COSTS,VIEWS,freeze,UNKNOWN


class Updates(unittest.TestCase):
    def test_information(self):
        rows=cases()
        self.assertEqual(len(rows),256)
        for t in rows:
            self.assertEqual(public_rule(visible(t,"P")),truth(t))
            self.assertEqual(public_rule(visible(t,"F")),truth(t))
            if t["kind"]=="binding":
                self.assertEqual(public_rule(visible(t,"O")),UNKNOWN)
            else:
                self.assertEqual(public_rule(visible(t,"O")),truth(t))
            self.assertNotIn("low",visible(t,"P"))
            self.assertNotIn("high",visible(t,"P"))
        self.assertEqual(Counter(x["route"] for x in rows),Counter(x["fake"] for x in rows))
    def test_costs(self):
        rows=cases()
        a={f"{m}/{v}":[public_rule(visible(t,v)) for t in rows] for m in COSTS for v in VIEWS}
        for p in freeze(rows,a).values():
            self.assertLessEqual(p["spend"],p["cap"])
            self.assertEqual(len(p["selected"]),len(set(p["selected"])))

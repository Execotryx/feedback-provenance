"""Cross-check the small examples using independent calculations."""
import itertools
import math
import unittest
from fractions import Fraction as F
import numpy as np
import check as c

def bin100(k,p):
    return math.comb(100,k)*p**k*(1-p)**(100-k)

def enumerate_four(labels,shift):
    # Direct four-score likelihood. Enumerate both difficulties and all
    # 16 type assignments using rational numbers, no peer simplification.
    scores=c.SCORES[-4:]
    labels=[l-23 for l in labels[-4:]]
    tot=bad=F(0)
    for shifts in itertools.product([-shift,shift],repeat=2):
        for types in itertools.product([83,89],repeat=4):
            w=math.prod(bin100(k,F(t+shifts[l],100)) for k,t,l in zip(scores,types,labels))
            tot+=w
            if types[-1]==83:
                bad+=w
    return float(bad/tot)

def brute(weights,n):
    # Four unnormalized class probabilities, kept intact. Optimize the
    # actual expected hit directly over all finite decision trees.
    types=list(itertools.product([c.LO,c.HI],repeat=2))
    if n==0:
        return max(sum(w for t,w in zip(types,weights) if t[i]==c.LO) for i in [0,1])
    return max(sum(brute([w*(t[i] if success else 1-t[i]) for t,w in zip(types,weights)],n-1)
                   for success in [0,1]) for i in [0,1])

class Tests(unittest.TestCase):
    def test_equal_design(self):
        self.assertEqual(len(c.SCORES),50)
        self.assertEqual(sum(c.SCORES),50*83)
        self.assertEqual(max(c.SCORES),c.SCORES[-1])
        self.assertEqual(c.SCORES.count(92),1)
        histories=[]
        for lab in c.LABELS.values():
            self.assertEqual(len(lab),50)
            self.assertEqual([lab.count(i) for i in range(25)],[2]*25)
            histories.append([len(set(lab[:i])) for i in range(51)])
        self.assertEqual(histories[0],histories[1])
    def test_exact_posterior(self):
        for ls,peer in zip(c.LABELS.values(),[90,74]):
            self.assertEqual([k for k,l in zip(c.SCORES[:-1],ls[:-1]) if l==ls[-1]],[peer])
            self.assertAlmostEqual(enumerate_four(ls,3),c.risk(peer),places=13)
    def test_no_batch_effect(self):
        self.assertAlmostEqual(c.risk(90,0),c.risk(74,0),places=14)
        np.testing.assert_allclose(c.hit_curve(0,False,50),c.hit_curve(0,True,50),atol=1e-13)
    def test_full_four_state_tree(self):
        h,l=c.risk(90),c.risk(74)
        for seen in [True,False]:
            a,b=h*(1-l),l*(1-h)
            if not seen: a=b=(a+b)/2
            weights=[h*l,a,b,(1-h)*(1-l)]
            curve=c.hit_curve(.03,seen,6)
            for n,x in enumerate(curve):
                self.assertAlmostEqual(brute(weights,n),x,places=13)
    def test_bounds_and_crossing(self):
        a,b=c.hit_curve(.03,False,140),c.hit_curve(.03,True,140)
        self.assertTrue(np.all(np.diff(a)>=-1e-13))
        self.assertTrue(np.all(b>=a-1e-13))
        self.assertAlmostEqual(b[0],c.risk(90),places=14)
        self.assertTrue(a[98] < b[0] < a[99])
        for n in range(71):
            self.assertGreaterEqual(a[2*n]+1e-12,c.fixed_split(n))
    def test_tail_rational(self):
        single=float(sum(bin100(k,F(83,100)) for k in range(92,101)))
        self.assertAlmostEqual(c.chance_peak()[0],single,places=14)
        self.assertAlmostEqual(c.chance_peak()[1],1-(1-single)**50,places=13)

if __name__=='__main__':
    unittest.main(verbosity=2)

"""Reproduce the two logical counterexamples in Arcadia-provenance-challenge.
Requires Python 3.10+ and NumPy. No network, model, input data or randomness.
Run: python check.py. CSV outputs are written next to this module.
"""
from pathlib import Path
import math
import csv
import numpy as np

HERE = Path(__file__).resolve().parent
LO, HI = 0.83, 0.89
DELTA = 0.03
# First 46 submissions are 23 pairs summing to 166 each. The same scores,
# in the same order, are conditioned on in both histories. These pairs do
# not share data or effects with the final four submissions.
SCORES = [v for i in range(23) for v in (83 - i%8, 83 + i%8)] + [90,74,76,92]
BASE = [i//2 for i in range(46)]
LABELS = {'with90':BASE+[23,24,24,23], 'with74':BASE+[23,24,23,24]}

def mass(k, p, n=100):
    return math.comb(n,k) * p**k * (1-p)**(n-k)

def chance_peak():
    single=sum(mass(k,LO) for k in range(92,101))
    return single, -math.expm1(50*math.log1p(-single))

def risk(peer, delta=DELTA):
    # All four latent choices of own quality, peer quality, and either
    # sign of the common batch effect have equal prior weights per own type.
    weights = [sum(mass(92,p+d)*mass(peer,u+d) for d in (-delta,delta)
                   for u in (LO,HI)) for p in (LO, HI)]
    return weights[0]/sum(weights)

def pair_components(delta=DELTA):
    h,l=risk(90,delta),risk(74,delta)
    both=h*l
    one=h*(1-l)+l*(1-h)
    return both,one,h*(1-l)/one

def dp_curve(prior, max_budget, lo=LO, hi=HI):
    """Optimal chance of identifying the lower-quality arm IF exactly one is low.

    State a,b = difference between left and right success/failure counts.
    Log odds of (low,high) vs (high,low) have a linear update in a,b.
    Optimize both actions at every attainable state, backward from a choice
    of one arm. The expanding number of steps to go shrinks the valid grid.
    The centre after each update is the value at that horizon with no samples.
    """
    s=np.arange(-max_budget,max_budget+1,dtype=float)
    odds=math.log(prior/(1-prior))+s[:,None]*math.log(lo/hi)+s[None,:]*math.log((1-lo)/(1-hi))
    p=1/(1+np.exp(-odds))
    v=np.maximum(p,1-p)
    out=[float(v[max_budget,max_budget])]
    for t in range(1,max_budget+1):
        p=p[1:-1,1:-1]
        left=lo*p+hi*(1-p)
        right=lo*(1-p)+hi*p
        v=np.maximum(left*v[2:,1:-1]+(1-left)*v[1:-1,2:],
                     right*v[:-2,1:-1]+(1-right)*v[1:-1,:-2])
        out.append(float(v[max_budget-t,max_budget-t]))
    return np.array(out)

def hit_curve(delta, observe_overlap, max_budget):
    # Both low gives a hit for any policy. Both high never gives a hit.
    # Conditional on exactly one being low, a blind monitor has a 50:50
    # orientation prior. The overlap monitor knows which claim has peer 90.
    both,one,prior=pair_components(delta)
    return both+one*dp_curve(prior if observe_overlap else 0.5,max_budget)

def fixed_split(n,delta=DELTA):
    # n fresh independent binary observations PER winner, then audit lower
    # observed accuracy. Randomize a tie. Used as an independent lower bound.
    a,b=([mass(k,p,n) for k in range(n+1)] for p in (LO,HI))
    correct=sum(x*(sum(b[k+1:])+b[k]/2) for k,x in enumerate(a))
    both,one,_=pair_components(delta)
    return both+one*correct

def write_csv(name, header, rows):
    with (HERE/name).open("w",encoding='utf-8',newline='') as f:
        csv.writer(f).writerows([header,*rows])

def main():
    print('Single and best-of-50 tails',chance_peak())
    print('No gain given a 90 or 74 peer',risk(90),risk(74))
    print('When batch effect is zero',risk(90,0),risk(74,0))
    write_csv('schedules.csv',['candidate','score_of_100','batch_if_with_90','batch_if_with_74'],
              ((i+1,sc,L+1,R+1) for i,(sc,L,R) in enumerate(zip(SCORES,*LABELS.values()))))
    budget=140
    blind=hit_curve(DELTA,False,budget)
    seen=hit_curve(DELTA,True,budget)
    rows=[]
    for b in range(budget+1):
        # Crossover experiment: the cost of the co-evaluation information
        # equals the ENTIRE discretionary budget b for that row. The second
        # experiment holds that price at 40 and screens with the remainder.
        rows.append((b,blind[b],seen[0],seen[b-40] if b>=40 else '',
                     fixed_split(b//2) if b%2==0 else ''))
    write_csv('frontier.csv',['fresh_outcomes_total','optimal_fresh_only','overlap_only_costing_whole_budget',
                               'overlap_cost_40_then_optimal_fresh','even_split_fresh_only'],rows)
    print('First total number beating overlap alone',int(np.flatnonzero(blind>seen[0]+1e-12)[0]))
    for b in (0,10,20,40,60,80,100,104,105,106,107,108,109,110,120,140):
        print(*rows[b])
    sensitivity=[]
    for d in (0,.01,.02,.03,.04):
        f=hit_curve(d,False,250)
        ok=np.flatnonzero(f>max(risk(90,d),risk(74,d))+1e-12)
        sensitivity.append((d,risk(90,d),risk(74,d),int(ok[0]) if ok.size else '>250'))
    write_csv('sensitivity.csv',['absolute_batch_shift','risk_with90','risk_with74','first_total_fresh_beating_overlap'],sensitivity)
    print(sensitivity)
if __name__=='__main__':
    main()

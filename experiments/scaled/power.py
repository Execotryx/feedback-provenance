"""Prospective design. No study responses or labels are inputs."""
import argparse
from math import log, sqrt
from pathlib import Path
import numpy as np
from ..tapes import encode

SEED = 291205
GATES = np.array([.10,-.10,-.10])
SIZES = [512,1024,2048,4096,8192,16384,32768]


def width(n):
    # Paired correctness differences lie in [-1,1]. Two tails times three gates.
    return sqrt(2*log(6/.05)/n)


def bounds(gains,n):
    w = width(n)
    lo,hi = np.maximum(-1,gains-w),np.minimum(1,gains+w)
    status = "fail" if (hi<GATES).any() else "pass" if (lo>=GATES).all() else "unresolved"
    return dict(gain=gains.tolist(),low=lo.tolist(),high=hi.tolist(),grade=status)


def simulate():
    rng = np.random.default_rng(SEED)
    curve = {}
    selected = None
    for n in SIZES:
        rates = []
        for gain in (.04,.16):
            # 30% discordant pairs per stratum. Independent examples.
            rows = []
            for g in (gain,0.,0.):
                x = rng.multinomial(n,[(.30+g)/2,(.30-g)/2,.70],size=10000)
                rows.append((x[:,0]-x[:,1])/n)
            data = np.stack(rows,axis=1)
            event = ((data+width(n)<GATES).any(axis=1) if gain<.10 else
                     (data-width(n)>=GATES).all(axis=1))
            rates.append(float(event.mean()))
        curve[str(n)] = rates
        if selected is None and min(rates)>=.9:
            selected = n
    if selected is None:
        raise ValueError("No size reached 90 percent")
    # A deliberately optimistic matched-slot scenario. Comparator-only hit probability .1,
    # history-only .3. Condition on discordances in a one-sided exact sign test.
    from math import comb
    detect = {}
    for slots in (5,10,15,20,40,80,100):
        draws = rng.multinomial(slots,[.10,.30,.60],size=10000)
        table = {(m,k):sum(comb(m,j) for j in range(k,m+1))/2**m
                 for m in range(slots+1) for k in range(m+1)}
        detect[str(slots)] = float(np.mean([table[int(a+b),int(b)]<=.05 for a,b,_ in draws]))
    return dict(seed=SEED,simulations=10000,confirm_power=curve,selected=selected,
                half_width=width(selected),paired_slot_power=detect)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--replay",action="store_true")
    a=p.parse_args()
    result=encode(simulate())+"\n"
    if a.replay:
        if a.out.read_text()!=result:
            raise ValueError("Changed design")
    else:
        with a.out.open("x",encoding="utf-8",newline="\n") as f:
            f.write(result)
    print(result)

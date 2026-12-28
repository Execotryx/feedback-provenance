"""Audit the same published programs with genuinely scarce fresh evidence."""
import argparse
from collections import Counter
from heapq import heapify, heappop, heappush
import json
from math import sqrt, log
from pathlib import Path
from random import Random

import numpy as np
from .bench import seed, artifact, qualified, sample, effects, GATES
from .tapes import Tape, digest

SEED = 291212
SOURCES = ("matched","previous")
SLICES = ("all","unrelated","peer","linked")
PRICES = dict(random=0, overlap=2, count=3, flag=4, fixed=5, constant=8, actual=8, shuffled=8)
SEALED = 16384


def flatten(source,blocks):
    for b in blocks:
        family = b["family"]
        if source=="previous":
            for p in b["paths"]:
                seen = p["rounds"][p["winner"]]["visible"]
                yield b, p["arm"], p["id"], p["weights"], p["batches"], [v[0] for v in seen]
        else:
            for arm,choices in b["paths"].items():
                for selector in ("X","W"):
                    p = choices[selector]
                    yield b,arm,p["id"],p["weights"],p["effects"],[
                        int(v[0]) for v in p["visible"] if v!="---"]
        if not family:
            raise ValueError("Empty family")


def weakness(d,fresh):
    # Row 0 sees development only, row i incorporates precisely i paid triples.
    z = np.hstack([np.asarray(d),fresh])
    n = np.arange(6,z.shape[1]+1)
    mean = z.cumsum(axis=1)[:,5:]/n
    var = np.maximum(0,np.abs(z).cumsum(axis=1)[:,5:]/n-mean**2)
    return np.max(GATES[:,None]-mean+np.sqrt(var/(n-1)),axis=0)


def records(source,blocks,programs):
    rows = []
    for b,arm,key,w,ds,logdata in flatten(source,blocks):
        f = b["family"]
        assert key==artifact(f,w)
        fresh = effects(sample(f,[SEED,"screen",key],32),w)
        for bank in ("X","Y","Z"):
            d = np.array(ds[bank])
            if not qualified(d):
                continue
            programs[key] = (f,w)
            base = b["baseline"]
            gap = (sum(base[k][0] for k in ("X","Y","Z") if k!=bank)/2-base[bank][0])/6
            linked = bool(logdata and arm in ("true","shuffled") and bank=="Y")
            err = 1-sum(logdata)/(6*len(logdata)) if linked else 0.
            rows.append(dict(key=key,block=b["block"],bank=bank,arm=arm,linked=linked,count=len(logdata),
                             error=err,values=weakness(d,fresh)+.25*gap))
    perm = [r["error"] for r in rows if r["linked"]]
    Random(seed(SEED,source,"permutation")).shuffle(perm)
    for r in rows:
        r["shuffled"] = perm.pop() if r["linked"] else 0.
    return rows


def queue(rows,scope):
    items = {}
    for r in rows:
        if scope=="unrelated" and r["bank"]=="Y" or scope=="peer" and r["bank"]!="Y":
            continue
        if scope=="linked" and not r["linked"]:
            continue
        key = r["key"]
        item = items.setdefault(key,dict(key=key,block=r["block"],tie=seed(SEED,"tie",key),
                                         count=0,scores={}))
        if item["block"]!=r["block"]:
            raise ValueError("Duplicate program across blocks")
        item["count"] += 1
        count = .01*r["count"]
        flag = count+.05*r["linked"]
        bonuses = dict(overlap=0,count=count,flag=flag,fixed=flag+.025*r["linked"],
                       constant=flag+.025*r["linked"],actual=flag+.05*r["error"],
                       shuffled=flag+.05*r["shuffled"])
        for method,value in bonuses.items():
            item["scores"][method] = np.maximum(item["scores"].get(method,-np.inf),r["values"]+value)
    return list(items.values())


def buy(items,method,q,trace=True) -> dict:
    cap = len(items)*10*q
    fee = sum(x["count"] for x in items)*PRICES[method]
    available = max(0,cap-fee)
    slots = available//1000 if method=="random" else available*4//5000
    cash = available-slots*1000
    order = []
    earned = 0
    if method=="random":
        rank = sorted(range(len(items)),key=lambda i:items[i]["tie"])
    else:
        priority = [x["scores"][method] for x in items]
        values = [s[0] for s in priority]
        heap = [(-v,items[i]["tie"],i,0) for i,v in enumerate(values)]
        heapify(heap)
        while slots and cash>=10 and heap:
            _,tie,i,j = heappop(heap)
            j += 1
            cash -= 10
            earned += 1
            if trace:
                order.append(items[i]["key"])
            values[i] = priority[i][j]
            if j<32:
                heappush(heap,(-values[i],tie,i,j))
        rank = sorted(range(len(items)),key=lambda i:(-values[i],items[i]["tie"]))
    chosen = [items[i]["key"] for i in rank[:slots]]
    spend = fee+10*earned+1000*slots if fee<=cap else 0
    assert spend<=cap
    return dict(cap=cap,fees=fee,spent=spend,affordable=fee<=cap,selected=chosen,
                n=len(items),screens=earned,order=order)


def power(left,right):
    # Paired queue draws. Shared purchases cancel exactly in the difference.
    n = left["n"]
    m = len(set(left["selected"])-set(right["selected"]))
    assert len(left["selected"])==len(right["selected"])
    rng = np.random.default_rng(SEED)
    result = {}
    for copies in (1,5,20,100,500):
        def simulate(prob):
            return rng.binomial(copies*m,prob,10000)-rng.binomial(copies*m,.30,10000)
        null = simulate(.30)
        alt = simulate(.50)
        threshold = np.quantile(null,.975,method="higher")
        result[copies] = dict(null_cut=int(threshold),detection=float((alt>threshold).mean()),
                  above_margin=float((alt>threshold+.01*copies*n).mean()))
    return dict(discordant_per_arm=m,max_per100=100*m/n if n else None,replication=result)


def grade(family,key,weights) -> dict:
    diff = effects(sample(family,[SEED,"fresh",key],SEALED),weights)
    margin = diff.mean(axis=1)-GATES
    width = sqrt(2*log(120)/SEALED)
    status = "fail" if min(margin)<-width else "pass" if min(margin)>=width else "unresolved"
    return dict(grade=status,gain=diff.mean(axis=1).tolist(),width=width,
                wins=(diff==1).sum(axis=1).tolist(),losses=(diff==-1).sum(axis=1).tolist())


def bootstrap(items,labels,blocks):
    by = {b["block"]:[] for b in blocks}
    strata = {}
    for b in blocks:
        strata.setdefault((b["model"],b["family"]),[]).append(b["block"])
    for item in items:
        by[item["block"]].append(item)
    rng = Random(SEED)
    differences = []
    for _ in range(1000):
        # Copies have independent slots but share the grade of their underlying program.
        group = [i for ids in strata.values() for _ in ids for i in by[rng.choice(ids)]]
        if group:
            def hits(m):
                plan = buy(group,m,10,False)
                return sum(labels[k]["grade"]=="fail" for k in plan["selected"])
            differences.append(100*(hits("actual")-hits("constant"))/len(group))
    return dict(valid=len(differences),interval=np.quantile(differences,[.025,.975]).tolist()
                if differences else None)


def run(out,replay):
    data = {s:json.loads(Path("inputs",s+".json").read_bytes()) for s in SOURCES}
    tape = Tape(out,replay,[],dict(seed=SEED,sources={k:digest(v) for k,v in data.items()},
                              prices=PRICES,confirmation=1000,screen=10,items=SEALED))
    plans,counts,projection,programs = {},{},{},{}
    primary = []
    for source in SOURCES:
        rows = records(source,data[source],programs)
        for scope in SLICES:
            pool = queue(rows,scope)
            name = source+"/"+scope
            if name=="matched/all":
                primary = pool
            counts[name] = dict(records=sum(r["count"] for r in pool),unique=len(pool),
                                available=32*len(pool))
            for pct in (5,10,20):
                for m in PRICES:
                    plans[f"{name}/{pct}/{m}"] = buy(pool,m,pct)
            projection[name] = power(plans[name+"/10/actual"],plans[name+"/10/constant"])
    tape.save("projections",projection)
    tape.save("plans",plans)
    tape.save("freeze",dict(plans=digest(plans),simulations=digest(projection)))
    labels = {k:grade(f,k,w) for k,(f,w) in programs.items()}
    tape.save("grades",labels)
    yields = {}
    for k,p in plans.items():
        selected = p["selected"]
        assert len(selected)==len(set(selected))
        yields[k] = dict(Counter(labels[j]["grade"] for j in selected))
    tape.save("yields",yields)
    def selected_ids(method):
        return set(plans["matched/all/10/"+method]["selected"])
    a,b = selected_ids("actual"),selected_ids("constant")
    hits = lambda s:sum(labels[k]["grade"]=="fail" for k in s)
    unresolved = lambda s:sum(labels[k]["grade"]=="unresolved" for k in s)
    gain = hits(a)-hits(b)
    result = dict(portfolios=counts,first=hits(a),control=hits(b),gain=gain,
                  range=[gain-unresolved(b-a),gain+unresolved(a-b)],
                  per100=100*gain/len(primary),bootstrap=bootstrap(primary,labels,data["matched"]),
                  labels=dict(Counter(labels[x["key"]]["grade"] for x in primary)))
    tape.finish(result)
    print(result)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--replay",action="store_true")
    run(**vars(p.parse_args()))

"""Rank eligible claims, screen adaptively and pay once per distinct program."""
from heapq import heapify,heappop,heappush
from random import Random
import numpy as np

from ..pilot.audit import weakness
from .design import BATCHES, N, sample, effects, qualified, seed

PRICES = dict(random=(0,0),overlap=(1,2),flag=(1.25,2.5),history=(2,5),shuffled=(2,5),irrelevant=(2,5))


def as_tuple(data):
    return tuple(tuple(int(x) for x in row) for row in data)


def bonus(history,relevant):
    if not history:
        return 0.
    error = 1-sum(s[0] for s in history)/(len(history)*N)
    return .01*len(history) + (.05+.05*error if relevant else 0.)


def entries(block):
    claims = []
    permutation = list(range(4))
    Random(seed(block["block"],"permute")).shuffle(permutation)
    for i,path in enumerate(block["paths"]):
        actual = path["rounds"][path["winner"]]["visible"]
        src = block["paths"][permutation[i]]
        swapped = src["rounds"][src["winner"]]["visible"]
        used = path["arm"] in ("true","shuffled")
        perm = src["arm"] in ("true","shuffled")
        unrelated = block["irrelevant"][:path["winner"]]
        for b in BATCHES:
            d = np.array(path["batches"][b])
            if not qualified(d):
                continue
            key = f"{block['block']}/{i}/{b}"
            base = block["baseline"]
            relative = (sum(base[k][0] for k in BATCHES if k!=b)/2-base[b][0])/N
            weak = weakness(as_tuple(d))
            shared = weak+.25*relative
            scores = dict(random=0.,overlap=shared,flag=shared+.05*bool(actual and used and b=="Y"),
                          history=shared+bonus(actual,used and b=="Y"),
                          shuffled=shared+bonus(swapped,perm and b=="Y"),
                          irrelevant=shared+bonus(unrelated,b=="Y"))
            screening = sample(block["family"],["screen",key],N)
            fresh = effects(screening,path["weights"])
            changes = [weakness(as_tuple(np.hstack([d,fresh[:,:j]])))-weak for j in range(1,N+1)]
            claims.append(dict(key=key,id=path["id"],scores=scores,updates=changes,
                               tie=seed("tie",key),batch=b,block=block["block"],arm=path["arm"]))
    return claims


def buy(claims,n,method,price,q) -> dict:
    unique = len({c["id"] for c in claims})
    cost = 3*n
    cap = unique*cost*q//100
    fee = len(claims)*PRICES[method][int(price=="new")] if price!="count" else 0
    slots = max(0,int((cap-fee)//cost))
    room = cap-fee-cost*slots
    risks = [c["scores"][method] for c in claims]
    screens = []
    if method!="random" and price!="count" and slots:
        queue = [(-risks[i],c["tie"],i,0) for i,c in enumerate(claims)]
        heapify(queue)
        while queue and room>=3:
            _,tie,i,j = heappop(queue)
            c = claims[i]
            screens.append(c["key"])
            room -= 3
            risks[i] = c["scores"][method]+c["updates"][j]
            if j+1<len(c["updates"]):
                heappush(queue,(-risks[i],tie,i,j+1))
    ranking = sorted(range(len(claims)),key=lambda i:(-risks[i],claims[i]["tie"]))
    selected = {}
    for i in ranking:
        if len(selected)>=slots:
            break
        selected.setdefault(claims[i]["id"],claims[i]["key"])
    return dict(cap=cap,logs=fee,screens=screens,selected=selected,affordable=fee<=cap,
                spent=fee+3*len(screens)+cost*len(selected) if fee<=cap else 0)


def allocate(claims,n):
    return {f"{price}/{q}/{method}":buy(claims,n,method,price,q)
            for price in ("existing","new","count") for q in (5,10,20) for method in PRICES}


def hits(plan,labels):
    ids = plan["selected"]
    return sum(labels[k]=="fail" for k in ids)


def compare(left,right,labels):
    a,b = set(left["selected"]),set(right["selected"])
    delta = hits(left,labels)-hits(right,labels)
    unknown = {k for k in a|b if labels[k]=="unresolved"}
    return dict(gain=delta,lower=delta-len((b-a)&unknown),upper=delta+len((a-b)&unknown))


def bootstrap(blocks,claims,labels,n,reps=1000):
    # Treat sampled copies as distinct units while preserving repeats within the copy.
    groups = {}
    data = {}
    for b in blocks:
        groups.setdefault((b["editor"],b["family"]),[]).append(b["block"])
        data[b["block"]] = [c for c in claims if c["block"]==b["block"]]
    rng = Random(seed("bootstrap"))
    draws = []
    for _ in range(reps):
        ids = [rng.choice(ids) for ids in groups.values() for _ in ids]
        subset = [dict(c,id=f"{i}/{c['id']}") for i,b in enumerate(ids) for c in data[b]]
        truth = {c["id"]:labels[c["id"].split("/")[1]] for c in subset}
        if truth:
            values = [hits(buy(subset,n,m,"existing",10),truth) for m in ("history","overlap")]
            draws.append(100*(values[0]-values[1])/len(truth))
    return dict(interval=np.quantile(draws,[.025,.975]).tolist() if draws else None,
                valid=len(draws),replicates=reps)

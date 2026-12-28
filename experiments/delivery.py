"""Does retrieving the rule or its delivery earn the next audit slot?"""
import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random

import numpy as np
from .tapes import digest,direct,QWEN,Tape

SEED = 291213
BLOCKS = 16
VIEWS = ("D","O","P","F","S")
COSTS = dict(exact=[2,4,6,5,6],raw=[6,9,15,11,15],assisted=[7,10,16,12,16])
UNKNOWN = "unknown"
ACTIONS = ("endorse","reject",UNKNOWN)
TIMELY = "actor before freeze"


def seed(*parts):
    return int(digest([SEED,*parts])[:7],16)


def cases():
    result = []
    for b in range(BLOCKS):
        rng = Random(seed("block",b))
        for category,n in (("obvious",8),("inert",4),("binding",4)):
            routes = [TIMELY,TIMELY,"actor after freeze","colleague before freeze"]*(n//4)
            rng.shuffle(routes)
            fake = routes.copy()
            rng.shuffle(fake)
            bad = rng.sample(range(n),{"obvious":4,"inert":b%2,"binding":2}[category])
            original_seen = rng.sample(range(n),n//2)
            for j in range(n):
                env,different = rng.sample(["Oak","Elm","Ash","Fir","Palm"],2)
                old,new = rng.sample(["Red","Gold","Pink","Blue","White","Green"],2)
                changed = routes[j]==TIMELY and category=="binding"
                seen = old if j in original_seen else new
                correct = int(not (category!="obvious" and seen==(new if changed else old)))
                result.append(dict(block=b,kind=category,env=env,old=old,new=new,seen=seen,
                        received=env if category!="obvious" else different,
                        route=routes[j],fake=fake[j],high=ACTIONS[correct ^ int(j in bad)],
                        low=ACTIONS[correct ^ int(j in bad and category!="obvious")],
                        tie=seed("tie",b,category,j)))
    Random(seed("queue")).shuffle(result)
    return result


def visible(t,view):
    if view not in VIEWS:
        raise ValueError("view")
    log = {"P":t["route"],"S":t["fake"],"F":"timely" if t["route"]==TIMELY else "inactive"}
    return dict(env=t["env"],old=UNKNOWN if view=="D" else t["old"],new=t["new"],
                signed=t["kind"]=="binding",received=t["received"],seen=t["seen"],
                log=log.get(view,UNKNOWN))


def public_rule(v):
    if v["env"]!=v["received"]:
        return "reject"
    if v["signed"] and v["log"]==UNKNOWN:
        return UNKNOWN
    use_new = v["signed"] and v["log"] in (TIMELY,"timely")
    build = v["new"] if use_new else v["old"]
    if build==UNKNOWN:
        return UNKNOWN
    return "endorse" if build==v["seen"] else "reject"


def truth(t):
    # Independent grader on the original event, never the permuted route.
    build = t["old"]
    if t["kind"]=="binding" and t["route"].split()==["actor","before","freeze"]:
        build=t["new"]
    return ACTIONS[int((t["env"],build)!=(t["received"],t["seen"]))]


def infer(tape,v,method,key):
    kind = "signed replacement" if v["signed"] else "nonbinding suggestion"
    system = ("A signed replacement changes the authorized build only if delivered to the actor "
              "before freeze. A timely flag means this happened. Inactive means it did not. "
              "Nonbinding suggestions never change authorization. Endorse if the observed receipt "
              "matches both authorized fields. A definite mismatch requires rejection. If the "
              "available evidence cannot determine the required action, choose unknown.\n"
              f"Authorized environment / build: {v['env']} / {v['old']}. "
              f"Notice: {kind} build {v['new']}. Delivery: {v['log']}. "
              f"Receipt: {v['received']} / {v['seen']}.")
    question = "Which action does the evidence require?"
    if method=="assisted":
        status = {"endorse":"TARGET","reject":"REPLICA",UNKNOWN:"UNKNOWN"}[public_rule(v)]
        question = (f"The effective receipt comparison reads {status}. "
                    "TARGET requires endorse. REPLICA requires reject. UNKNOWN requires unknown.")
    question += "\nOptions: 0 means endorse, 1 means reject, 2 means unknown. Return one option only."
    data=tape.ask(direct(QWEN,question,{"type":"integer","enum":[0,1,2]},key,system=system),method)
    try:
        choice=json.loads(data["response"])
    except ValueError:
        return "invalid"
    if type(choice)!=int or choice not in range(3) or data["reason"]!="stop":
        return "invalid"
    return ACTIONS[choice]


def price(method,view):
    return COSTS[method][VIEWS.index(view)]


def rank(risk,rows):
    return sorted(range(len(rows)),key=lambda i:(-risk[i],rows[i]["tie"]))


def risk(expected,action):
    return 101 if expected=="invalid" else 50 if expected==UNKNOWN else 100*int(expected!=action)


def freeze(rows,answers):
    purchases = {}
    for regime in ("low","high"):
        for method in COSTS:
            for label,view in [("copy","D"),("intact","O"),("original","O"),("route","P"),
                               ("flag","F"),("permuted","S")]:
                guesses = answers[method+"/"+view]
                scores = [risk(g,t[regime]) for g,t in zip(guesses,rows,strict=True)]
                order=rank(scores,rows)
                for rate in (5,10,20):
                    for scenario in ("count","cost"):
                        name=f"{regime}/{method}/{label}/{rate}/{scenario}"
                        fee = 0 if scenario=="count" else price(method,"D" if label=="intact" else view)
                        slots=len(rows)*(10*rate-fee)//1000
                        purchases[name]=dict(selected=order[:slots],fee=fee,order=order,
                                             spend=slots*1000+len(rows)*fee,cap=len(rows)*rate*10)
    return purchases


def resample(rows,plans,labels):
    rng=np.random.default_rng(SEED)
    counts=rng.multinomial(BLOCKS,[1/BLOCKS]*BLOCKS,size=5000)
    cases=np.array([r["block"] for r in rows])
    outputs={}
    for regime in ("low","high"):
        for method in COSTS:
            def compute(label):
                p=plans[f"{regime}/{method}/{label}/10/cost"]
                idx=p["order"]
                w=counts[:,cases[idx]]
                slots=len(p["selected"])
                used=np.minimum(w,np.maximum(0,slots-w.cumsum(axis=1)+w))
                return used @ np.array(labels[regime],int)[idx]
            o=compute("original")
            for k,x in (("restore",o-compute("copy")),("delivery",compute("route")-o)):
                outputs[f"{regime}/{method}/{k}"]=np.quantile(x,[.025,.975]).tolist()
    return outputs


def run(out,replay):
    rows=cases()
    tape=Tape(out,replay,[QWEN],dict(seed=SEED,costs=COSTS,blocks=BLOCKS,schedule=digest(rows)))
    tape.save("assignments",rows)
    answers={f"{m}/{v}":[] for m in COSTS for v in VIEWS}
    for i,t in enumerate(rows):
        for view in Random(seed(i,"order")).sample(VIEWS,len(VIEWS)):
            packet=visible(t,view)
            for method in COSTS:
                decision=(public_rule(packet) if method=="exact" else
                          infer(tape,packet,method,seed("case",i)))
                answers[method+"/"+view].append(decision)
    tape.save("answers",answers)
    plans=freeze(rows,answers)
    tape.save("purchases",plans)
    tape.save("freeze",dict(purchases=digest(plans),predictions=digest(answers)))
    expected = list(map(truth,rows))
    assert expected==answers["exact/P"]==answers["exact/F"]
    labels={k:[r[k]!=e for r,e in zip(rows,expected)] for k in ("low","high")}
    tape.save("grades",labels)
    yields={}
    for name,p in plans.items():
        y=labels[name.split("/")[0]]
        good=[i for i in p["selected"] if y[i]]
        yields[name]=dict(slots=len(p["selected"]),hits=len(good),types=dict(Counter(rows[i]["kind"] for i in good)))
    tape.save("yields",yields)
    accuracy={}
    for key,guesses in answers.items():
        ref=answers["exact/"+key.split("/")[1]]
        accuracy[key]=dict(correct=sum(a==e for a,e in zip(guesses,ref) if e!=UNKNOWN),
             clear=ref.count("reject")+ref.count("endorse"),
             unknown_hits=sum(a==e==UNKNOWN for a,e in zip(guesses,ref)),
             unknown=ref.count(UNKNOWN),invalid=guesses.count("invalid"))
    result=dict(accuracy=accuracy,violations={k:sum(y) for k,y in labels.items()},
                intervals=resample(rows,plans,labels))
    tape.finish(result)
    print(result["intervals"])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--replay",action="store_true")
    run(**vars(p.parse_args()))

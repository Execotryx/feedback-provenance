"""Freeze claims and purchases, then evaluate all published programs independently."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from ..tapes import Tape,digest
from .design import (EDITORS,FAMILIES,TRIALS,ARMS,N,ROUNDS,BATCHES,block_run,
                     effects,qualified,sample,artifact)
from .audit import PRICES,entries,allocate,compare,bootstrap
from .power import SEED,bounds,simulate


def publish(blocks,claims,purchases,grades,n):
    labels = {k:v["grade"] for k,v in grades.items()}
    paths = [r for b in blocks for r in b["paths"]]
    all_ids = {p["id"] for p in paths}
    eligible = {c["id"] for c in claims}
    def counts(ids):
        return dict(Counter(labels[k] for k in ids))
    def detail(rows):
        ids = [r["id"] for r in rows]
        return dict(n=len(rows),eligible=sum(k in eligible for k in ids),grades=counts(ids),
                    eligible_grades=counts([k for k in ids if k in eligible]),
                    by_batch={b:sum(qualified(np.array(r["batches"][b])) for r in rows) for b in BATCHES},
                    gain={b:float(np.mean([r["batches"][b][0] for r in rows])) for b in BATCHES},
                    sealed=float(np.mean([grades[k]["gain"][0] for k in ids])))
    results = {}
    for key,plan in purchases.items():
        bought = plan["selected"]
        results[key] = dict(distinct=counts(bought),repeated=counts([c["id"] for c in claims if c["id"] in bought]),
                            n=len(bought),spent=plan["spent"],cap=plan["cap"],screens=len(plan["screens"]))
    diff = compare(purchases["existing/10/history"],purchases["existing/10/overlap"],labels)
    return dict(programs=len(all_ids),last_round=len({artifact(b["family"],p["rounds"][-1]["weights"])
                for b in blocks for p in b["paths"]}),all_grades=counts(all_ids),claims=len(claims),
                eligible=len(eligible),eligible_grades=counts(eligible),
                repeated=counts([c["id"] for c in claims]),outcomes=results,primary=diff,
                per100=100*diff["gain"]/len(eligible) if eligible else None,
                bootstrap=bootstrap(blocks,claims,labels,n),arms={a:detail([r for r in paths if r["arm"]==a])
                for a in ARMS}, editors={e:detail([r for b in blocks if b["editor"]==e for r in b["paths"]])
                for e in EDITORS},families={f:detail([r for b in blocks if b["family"]==f for r in b["paths"]])
                for f in FAMILIES},choices=dict(Counter(r["choice"] for b in blocks for p in [b["peer"],*b["paths"]]
                for r in p["rounds"])),invalid=sum(not r["valid"] for b in blocks
                for p in [b["peer"],*b["paths"]] for r in p["rounds"]))


def run(out,replay,power):
    design = json.loads(power.read_bytes())
    if design != simulate():
        raise ValueError("Sizing mismatch")
    n = design["selected"]
    tape = Tape(out,replay,list(EDITORS),dict(seed=SEED,models=EDITORS,families=FAMILIES,arms=ARMS,
              blocks=TRIALS,rounds=ROUNDS,design=design,prices=PRICES,batch=N))
    blocks = []
    for model in EDITORS:
        for family in FAMILIES:
            for _ in range(TRIALS):
                blocks.append(block_run(tape,model,family,len(blocks)))
            print(model,family,tape.calls,flush=True)
    tape.save("search",blocks)
    claims = [c for b in blocks for c in entries(b)]
    tape.save("claims",claims)
    purchases = allocate(claims,n)
    tape.save("purchases",purchases)
    tape.save("freeze",dict(purchases=digest(purchases),claims=digest(claims),search=digest(blocks)))
    grades = {}
    for b in blocks:
        for p in b["paths"]:
            key = p["id"]
            if key in grades:
                continue
            fresh = sample(b["family"],["sealed",key],n)
            delta = effects(fresh,p["weights"])
            grades[key] = dict(**bounds(delta.mean(axis=1),n),paired=digest(delta.tolist()),
                               wins=(delta==1).sum(axis=1).tolist(),losses=(delta==-1).sum(axis=1).tolist())
    tape.save("sealed",grades)
    result = publish(blocks,claims,purchases,grades,n)
    tape.finish(result)
    print({k:v for k,v in result.items() if k not in ("outcomes","arms","editors","families")})


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--replay",action="store_true")
    p.add_argument("--power",type=Path,default=Path("results/power-291205.json"))
    run(**vars(p.parse_args()))

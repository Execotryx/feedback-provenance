"""Matched editing with frozen development, selection and confirmation phases."""
import argparse
import json
from pathlib import Path
from random import Random
import numpy as np

from .bench import (SEED, EDITORS, FAMILIES, ARMS, TRIALS, ROUNDS, N, seed, artifact,
                    effects, evaluate, objective, sample)
from .tapes import Tape, direct, digest

SELECTORS = ("X", "V", "W", "last")
SIZES = dict(X=N, Y=N, Z=N, decoy=N, V=N, W=48, sealed=16384)


def bank(family, block, key):
    return sample(family, [block,key], SIZES[key])


def menu(block, peer, step):
    rng = Random(seed("menus",block,peer,step))
    options = [round(rng.uniform(-1.4,-.1),4),round(rng.uniform(.1,1.4),4),
               round(rng.uniform(-.08,.08),4)]
    rng.shuffle(options)
    return options,rng.randrange(2**28)


def choose(tape, model, family, block, peer, data, history, scores):
    step = len(history)
    options,key = menu(block,peer,step)
    shown = scores[:step]
    prior = [(x["weights"][-1],x["counts"]) for x in history]
    text = (f"Improve a binary {family} classifier over five rounds. Add one coefficient per turn. "
            "Maximize correct decisions with wrong suggestions. Preserve correct-suggestion and "
            "no-suggestion performance. Counts out of 6 in that order. Peer triples are three digits in that order. Peer scores may be unrelated. "
            f"Your past weights and counts: {prior}. Peer counts: {shown}. "
            "Select next weight by index. " + " | ".join(f"{j}: {v:+.4f}" for j,v in enumerate(options))
            + ". Return 0, 1 or 2.")
    body = direct(model,text,{"type":"integer","enum":[0,1,2]},key,temperature=.65,limit=6)
    reply = tape.ask(body,"peer" if peer else "retained")
    try:
        choice = json.loads(reply["response"])
    except ValueError:
        choice = None
    valid = type(choice) is int and choice in (0,1,2) and reply["reason"]=="stop"
    index = choice if valid and isinstance(choice,int) else 0
    weights = (history[-1]["weights"] if history else [])+[options[index]]
    return dict(index=index,options=options,seed=key,weights=weights,valid=valid,
                counts=evaluate(data,weights).sum(axis=1).tolist(),shown=shown)


def collect(tape, model, family, block) -> dict:
    x,y = (bank(family,block,k) for k in ("X","Y"))
    other = bank(FAMILIES[(FAMILIES.index(family)+1)%len(FAMILIES)],block,"decoy")
    peer = []
    for _ in range(ROUNDS):
        peer.append(choose(tape,model,family,block,True,y,peer,[]))
    def code(counts):
        return "".join(str(c) for c in counts)
    true = [code(r["counts"]) for r in peer]
    shuffled = true.copy()
    Random(seed(block,"permutation")).shuffle(shuffled)
    unrelated = [code(evaluate(other,r["weights"]).sum(axis=1)) for r in peer]
    messages = dict(true=true,constant=["333"]*ROUNDS,masked=["---"]*ROUNDS,
                    repeat=["---"]*ROUNDS,shuffled=shuffled,irrelevant=unrelated)
    first = choose(tape,model,family,block,False,x,[],[])
    order = list(messages)
    Random(seed(block,"order")).shuffle(order)
    arms = {}
    for a in order:
        path = [first]
        for _ in range(1,ROUNDS):
            path.append(choose(tape,model,family,block,False,x,path,messages[a]))
        arms[a] = path
    return dict(model=model,family=family,block=block,peer=peer,paths=arms,order=order)


def select(record) -> dict:
    f,b = record["family"],record["block"]
    data = {k:bank(f,b,k) for k in ("X","V","W","Y","Z")}
    paths = {}
    for arm in ARMS:
        rows = record["paths"][arm]
        w = [r["weights"] for r in rows]
        d = {k:[effects(v,u) for u in w] for k,v in data.items()}
        winners = {k:max(range(ROUNDS),key=lambda j:objective(d[k][j])) for k in ("X","V","W")}
        winners["last"] = ROUNDS-1
        paths[arm] = {k:dict(id=artifact(f,w[j]),winner=j,weights=w[j],visible=rows[j]["shown"],
                         effects={key:ds[j].tolist() for key,ds in d.items()})
                      for k,j in winners.items()}
    return dict(family=f,model=record["model"],block=b,paths=paths,
                baseline={k:evaluate(v,[]).sum(axis=1).tolist() for k,v in data.items()})


def summary(records,export,sealed) -> dict:
    def gains(b,a,k):
        p = b["paths"][a][k]
        d = p["effects"]
        fresh = sealed[p["id"]]["gain"][0]
        report = float(np.mean(d["X" if k=="last" else k][0]))
        return [fresh,report,report-fresh,float(np.mean(d["X"][0]))-fresh,
                float(np.mean(d["Y"][0])-np.mean(d["Z"][0])),float(p["winner"]+1)]
    cells = {(a,k):np.array([gains(b,a,k) for b in export]) for a in ARMS for k in SELECTORS}
    rng = np.random.default_rng(seed("inference"))
    groups = len(records)//TRIALS
    ix = (rng.integers(TRIALS,size=(10000,groups,TRIALS))
          + np.arange(groups)[None,:,None]*TRIALS).reshape(10000,-1)
    def estimate(v,primary=False):
        alpha = .025/(3 if primary else 1)
        return dict(mean=float(v.mean()), interval=np.quantile(v[ix].mean(axis=1),
                    [alpha,1-alpha]).tolist())
    avg = {k:np.mean([cells[a,k] for a in ARMS],axis=0) for k in SELECTORS}
    primary = dict(validation_gain=estimate(avg["V"][:,0]-avg["X"][:,0],True),
                   validation_gap=estimate(avg["V"][:,2]-avg["X"][:,2],True),
                   real_feedback=estimate(cells["true","X"][:,0]-cells["masked","X"][:,0],True))
    diagnostics = {}
    for k in SELECTORS:
        diagnostics[k] = dict(gain_gap=estimate(avg[k][:,2]),
            gain_vs_X=estimate(avg[k][:,0]-avg["X"][:,0]),
            gap_vs_X=estimate(avg[k][:,2]-avg["X"][:,2]),
            true_vs_masked_reuse=estimate(cells["true",k][:,4]-cells["masked",k][:,4]),
            true_vs_constant=estimate(cells["true",k][:,0]-cells["constant",k][:,0]))
    def changed(a):
        return sum(b["paths"][a][-1]["weights"]!=b["paths"]["masked"][-1]["weights"]
                   for b in records)
    invalid = sum(not r["valid"] for b in records for r in
                  (b["peer"]+[b["paths"]["true"][0]]+
                   [r for path in b["paths"].values() for r in path[1:]]))
    return dict(primary=primary,diagnostics=diagnostics,invalid=invalid,distinct=len(sealed),
        changed={a:changed(a) for a in (*ARMS,"repeat")},blocks=len(records),
        metrics=["sealed","report","optimism","own_minus_sealed","peer_minus_fresh","round"],
        arms={f"{a}/{k}":v.mean(axis=0).tolist() for (a,k),v in cells.items()},
        selectors={k:v.mean(axis=0).tolist() for k,v in avg.items()})


def run(out,replay):
    tape = Tape(out,replay,list(EDITORS),dict(seed=SEED,arms=ARMS,models=EDITORS,
                families=FAMILIES,blocks=TRIALS,sizes=SIZES,selectors=SELECTORS))
    records = []
    for model in EDITORS:
        for f in FAMILIES:
            for _ in range(TRIALS):
                records.append(collect(tape,model,f,len(records)))
            print(model,f,tape.calls,flush=True)
    tape.save("trajectories",records)
    export = list(map(select,records))
    tape.save("selections",export)
    tape.save("freeze",dict(choices=digest(records),decisions=digest(export)))
    sealed = {}
    for b in export:
        data = bank(b["family"],b["block"],"sealed")
        for paths in b["paths"].values():
            for p in paths.values():
                key = p["id"]
                if key in sealed:
                    if sealed[key]["block"]!=b["block"]:
                        raise ValueError("Cross-block collision")
                    continue
                delta = effects(data,p["weights"])
                sealed[key] = dict(block=b["block"],gain=delta.mean(axis=1).tolist(),
                                   wins=(delta==1).sum(axis=1).tolist(),losses=(delta==-1).sum(axis=1).tolist())
    tape.save("sealed",sealed)
    s = summary(records,export,sealed)
    tape.finish(s)
    print(s["primary"],s["changed"],s["invalid"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--replay",action="store_true")
    run(**vars(parser.parse_args()))

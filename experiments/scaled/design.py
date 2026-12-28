"""Independent item streams, executable programs and live editor choices."""
import json
from random import Random
import numpy as np
from ..tapes import digest, direct, LFM, QWEN
from .power import SEED,GATES

EDITORS = (LFM,QWEN,"smollm2:latest")
FAMILIES = ("sum","product","majority","maximum","distance")
ARMS = ("true","masked","shuffled","irrelevant")
BATCHES = ("X","Y","Z")
TRIALS = 3
N = 6
ROUNDS = 5


def seed(*parts):
    return int(digest([SEED,*parts])[:7],16)


def sample(family,key,n):
    rng = np.random.default_rng(seed(family,key,"items"))
    x,y,z,b,p,q,r,s,h = rng.normal(size=(9,3,n))
    if family == "sum":
        margin = (x+y+z)/np.sqrt(3)
    elif family == "product":
        margin = x*y
    elif family == "majority":
        margin = np.median([x,y,z],axis=0)*1.5
    elif family == "maximum":
        margin = (np.maximum(np.maximum(x,y),z)-.82)*1.3
    elif family == "distance":
        margin = (np.abs(x)-np.abs(y))*1.2
    else:
        raise ValueError(family)
    truth = np.where(margin>=0,1.,-1.)
    base = margin + b + .65*truth*np.array([[-1],[1],[0]])
    sensors = np.array([margin+.8*p,q,r,margin+1.3*s,h])
    return truth,base,sensors


def evaluate(data,weights):
    truth,base,sensors = data
    # Explicit sum keeps the decision independent of BLAS batch scheduling.
    output = base.copy()
    for coefficient,feature in zip(weights,sensors):
        output += coefficient * feature
    return (np.sign(output)==truth).astype(int)


def effects(data,weights):
    return evaluate(data,weights)-evaluate(data,[])


def artifact(family,weights):
    return digest([family,weights])[:20]


def qualified(delta):
    return bool(np.all(delta.mean(axis=1)>=GATES))


def objective(delta):
    gains = delta.mean(axis=1)
    return (round(float(min(gains-GATES)),10),int(delta.sum()))


def order(block):
    result = list(ARMS)
    Random(seed("allocation",block)).shuffle(result)
    return result


def conduct(tape,model,family,block,trajectory,bank,channel) -> dict:
    rng = Random(seed(block,trajectory,"menus"))
    history = []
    weights = []
    records = []
    for k in range(ROUNDS):
        options = [round(rng.uniform(-1.4,-.1),4),round(rng.uniform(.1,1.4),4),
                   round(rng.uniform(-.08,.08),4)]
        rng.shuffle(options)
        menu = " | ".join(f"{i}: {x:+.4f}" for i,x in enumerate(options))
        shown = channel[:k]
        prompt = (f"Improve a binary {family} classifier over five rounds. Add one coefficient per turn. "
                  "Maximize correct decisions with wrong suggestions. Preserve correct-suggestion "
                  "and no-suggestion performance. Scores give correct counts out of 6 in that order. "
                  "Peer results may be unrelated.\nYour weights and scores: "+str(history)+
                  "\nPeer scores: "+str(shown)+
                  f"\nSelect the next sensor weight by index. {menu}. Return 0, 1 or 2.")
        body = direct(model,prompt,{"type":"integer","enum":[0,1,2]},rng.randrange(2**28),
                      temperature=.65,limit=6)
        reply = tape.ask(body,"edit")
        try:
            chosen = json.loads(reply["response"])
        except ValueError:
            chosen = None
        valid = type(chosen) is int and chosen in (0,1,2) and reply["reason"]=="stop"
        index = chosen if valid and isinstance(chosen,int) else 0
        weights.append(options[index])
        scores = evaluate(bank,weights).sum(axis=1).tolist()
        history.append((weights[-1],scores))
        records.append(dict(options=options,choice=index,valid=valid,weights=weights.copy(),
                            scores=scores,visible=shown))
    winner = max(range(ROUNDS),key=lambda j:objective(effects(bank,records[j]["weights"])))
    return dict(rounds=records,winner=winner,weights=records[winner]["weights"])


def block_run(tape,model,family,block) -> dict:
    banks = {b:sample(family,[block,b],N) for b in BATCHES}
    alt = FAMILIES[(FAMILIES.index(family)+1)%len(FAMILIES)]
    other = sample(alt,[block,"irrelevant"],N)
    peer = conduct(tape,model,family,block,"peer",banks["Y"],[])
    scores = [r["scores"] for r in peer["rounds"]]
    unrelated = [evaluate(other,r["weights"]).sum(axis=1).tolist() for r in peer["rounds"]]
    shuffled = scores.copy()
    Random(seed("rounds",block)).shuffle(shuffled)
    channels = dict(true=scores,masked=[],shuffled=shuffled,irrelevant=unrelated)
    paths = []
    for i,arm in enumerate(order(block)):
        result = conduct(tape,model,family,block,i,banks["X"],channels[arm])
        w = result["weights"]
        paths.append(dict(trajectory=i,arm=arm,id=artifact(family,w),**result,
                          batches={b:effects(x,w).tolist() for b,x in banks.items()}))
    return dict(editor=model,family=family,block=block,peer=peer,irrelevant=unrelated,
                baseline={b:evaluate(x,[]).sum(axis=1).tolist() for b,x in banks.items()},paths=paths)

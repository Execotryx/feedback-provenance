"""Classifier equations retained from the scaled experiment. Fresh, independent streams."""
import numpy as np
from .tapes import digest, LFM, QWEN

SEED = 291211
GATES = np.array([.10,-.10,-.10])

EDITORS = (LFM,QWEN,"smollm2:latest")
FAMILIES = ("sum","product","majority","maximum","distance")
ARMS = ("true","masked","constant","shuffled","irrelevant")
BATCHES = ("X","Y","Z")
TRIALS = 8
N = 6
ROUNDS = 5


def seed(*parts):
    return int(digest([SEED,*parts])[:12],16)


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

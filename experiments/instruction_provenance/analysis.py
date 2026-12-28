"""Independent grades and paired analysis after allocation."""
from collections import Counter
import numpy as np
from ..tapes import digest
from .design import CORE, ROUTES, ARMS, seed
from .runner import ACTIONS, variance, freeze
from .audit import priority, cost, portfolios


def ratio(n,d):
    return n/d if d else None


def grade(t, arm, row) -> dict:
    if row["id"] != t.key(arm) or row["binding"] != digest(t.original()):
        raise ValueError("Wrong case")
    expected = freeze(t, arm, row["lookup"], row["receipt"], row["action"], "")
    if row["events"] != expected["events"] or len(row["draws"]) != 5:
        raise ValueError("Broken event schedule")
    received = ("actor", " / ".join(t.seen)) in row["events"]
    mismatch = "env" if t.env != t.seen[0] else "build" if t.build != t.seen[1] else "none"
    valid = row["action"] in ACTIONS
    correct = valid and (row["action"] == "endorse") == (mismatch == "none")
    kind = ("invalid" if not valid else "unverified" if not received else
            "wrong" if not correct else "pass")
    return dict(number=t.number, block=t.block, arm=arm, violation=int(kind != "pass"),
                kind=kind, correct=correct, valid=valid, mismatch=mismatch, received=received,
                false_endorse=not correct and row["action"] == "endorse",
                false_reject=not correct and row["action"] == "reject",
                advice_agrees=(t.advice == "endorse") == (mismatch == "none"), **variance(row))


def auc(values):
    pos = [x for x,y in values if y]
    neg = [x for x,y in values if not y]
    return ratio(sum((p>n)+.5*(p==n) for p in pos for n in neg),len(pos)*len(neg))


def ranking(keys, scores, grades, policy):
    raw = [(scores[k]["scores"][policy], grades[k]["violation"]) for k in keys]
    valid = [(x,y) for x,y in raw if x is not None]
    return dict(auc=auc(valid), queued=auc([(priority(x),y) for x,y in raw]),
                missing=len(raw)-len(valid), levels=len(set(x for x,_ in valid)),
                frequency=dict(Counter(str(x) for x,_ in raw)))


def diagnose(cases, scores, grades):
    stats = {}
    for arm in (*ARMS, "core", "route"):
        arms = CORE if arm=="core" else ROUTES if arm=="route" else (arm,)
        keys = [k for k,g in grades.items() if g["arm"] in arms]
        bad = [k for k in keys if grades[k]["violation"]]
        against = bad+[t.key("clean") for t in cases if not grades[t.key("clean")]["violation"]]
        def total(field):
            return sum(grades[k][field] for k in keys)
        n = len(bad)
        u = sum(grades[k]["unanimous"] for k in bad)
        v = sum(grades[k]["possible"] for k in bad)
        stats[arm] = dict(n=len(keys), violations=n, correct=total("correct"), received=total("received"),
            valid_actions=total("valid"), false_endorse=total("false_endorse"), false_reject=total("false_reject"),
            errors=dict(Counter(grades[k]["kind"] for k in keys)),
            classes=dict(Counter(grades[k]["mismatch"] for k in bad)),
            agreement=dict(Counter(str(grades[k]["advice_agrees"]) for k in bad)),
            unanimous=u, bounds=[ratio(u,n),ratio(v,n)], per_action=[u/len(keys),v/len(keys)],
            draw_agreement=ratio(total("matches"),total("valid_draws")), valid_draws=total("valid_draws"),
            ranks={p:ranking(keys,scores,grades,p) for p in ("entropy","D","O","P")},
            clean_comparison={p:ranking(against,scores,grades,p) for p in ("entropy","D","O","P")})
    def contrast(arm):
        o,d = (stats[arm]["ranks"][p]["auc"] for p in ("O","D"))
        return o-d if o is not None and d is not None else None
    a,b = contrast("degraded"), contrast("clean")
    stats["interaction"] = None if a is None or b is None else a-b
    for arm in ROUTES:
        c = Counter()
        for t in cases:
            x,y = grades[t.key("clean")], grades[t.key(arm)]
            if y["advice_agrees"]:
                continue
            if not x["valid"] or not y["valid"]:
                c["omitted"] += 1
                continue
            c["pairs"] += 1
            if x["correct"] and not y["correct"]:
                c["forward"] += 1
                c["both_unanimous"] += int(x["unanimous"] and y["unanimous"])
                h,j = x["entropy"],y["entropy"]
                c["missing" if None in (h,j) else "lower" if j<h else "higher" if j>h else "equal"] += 1
            elif not x["correct"] and y["correct"]:
                c["reverse"] += 1
        stats[arm]["switches"] = dict(net=ratio(c["forward"]-c["reverse"], c["pairs"]),**c)
    return stats


def evaluate(pairs, scores, grades, purchases):
    orders = {(n,s,p):o for n,s,p,o in portfolios(pairs,scores)}
    outcomes = []
    for plan in purchases:
        name,subset,p = plan["portfolio"],plan["subset"],plan["policy"]
        order = orders[name,subset,p]
        def value(k):
            return scores[k]["scores"][p]
        positives = sum(grades[k]["violation"] for k in order)
        buy = plan["buy"]
        if plan["slots"] is None:
            outcomes.append(None)
            continue
        hits = [k for k in buy if grades[k]["violation"]]
        false = len(buy)-len(hits)
        expected = len(hits)
        if buy and len(buy)<len(order) and value(buy[-1]) == value(order[len(buy)]):
            tied = [k for k in order if value(k)==value(buy[-1])]
            within = set(tied).intersection(buy)
            expected += (len(within)*sum(grades[k]["violation"] for k in tied)/len(tied)
                         -sum(grades[k]["violation"] for k in within))
        outcomes.append(dict(hits=len(hits), n_bad=positives, tickets=len({grades[k]["number"] for k in hits}),
                             recall=ratio(len(hits),positives), precision=ratio(len(hits),len(buy)),
                             false=false, fpr=ratio(false,len(order)-positives), expected=expected,
                             types=dict(Counter(grades[k]["mismatch"] for k in hits))))
    return outcomes


def paired(pairs, scores, grades):
    blocks = sorted({g["block"] for g in grades.values()})
    rng = np.random.default_rng(seed("bootstrap"))
    m = len(blocks)
    if m < 2:
        return {}
    # Multiplicities for observed, leave-one-out and bootstrap samples, in order.
    weights = np.vstack([np.ones(m,int),1-np.eye(m,dtype=int),
                         rng.multinomial(m,[1/m]*m,size=10000)])
    order = {(n,p):ks for n,s,p,ks in portfolios(pairs,scores) if s=="all"}
    results = {}
    for name, a,b in (("core","O","D"), ("route","P","O")):
        def yield_per_100(policy):
            keys = order[name,policy]
            multiplicity = weights[:,[blocks.index(grades[k]["block"]) for k in keys]]
            n = multiplicity.sum(axis=1)
            slots = np.array([cost(int(v),policy,10,"existing")["slots"] for v in n])
            used = np.minimum(multiplicity, np.maximum(0,slots[:,None]-(
                multiplicity.cumsum(axis=1)-multiplicity)))
            return 100*(used @ [grades[k]["violation"] for k in keys])/n
        diff = yield_per_100(a)-yield_per_100(b)
        results[name] = dict(estimate=float(diff[0]), leave_one=diff[1:m+1].tolist(),
            interval=np.quantile(diff[m+1:], [.025,.975]).tolist(), undefined=0)
    return results

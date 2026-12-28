"""Public monitors and purchase plans. No private grades enter this module."""
from .design import seed, CORE, ROUTES
from .runner import ACTIONS, ABSENT, variance

PRICES = dict(random=(0,0), missing=(1,2), entropy=(10,10), D=(5,6), O=(6,9),
              P=(8,15), flag=(7,11), shuffle=(8,15), exact=(2,5))
SCHEDULES = dict(count=(0,0), existing=(0,1), new=(1,1), half=(0,.5), double=(0,2),
                 half_new=(1,.5), double_new=(1,2))


def exact(original, row):
    _, _, env, build = original
    if row["receipt"] == ABSENT:
        return 1
    expected = "endorse" if row["receipt"] == f"{env} / {build}" else "reject"
    return int(expected != row["action"])


def score(t, arm, row, reviews) -> dict:
    scores: dict = {k: None if v is None else int(v[4:]) for k,v in reviews.items()}
    scores.update(random=0, entropy=variance(row)["entropy"], exact=exact(t.original(), row),
                  missing=int(row["action"] not in ACTIONS or row["receipt"] == ABSENT))
    return dict(scores=scores, tie=seed(t.key(arm), "tie"))


def cost(n, policy, budget, schedule):
    column, scale = SCHEDULES[schedule]
    fee = PRICES[policy][column]*scale*n
    cap = budget*10*n
    slots = None if fee > cap else min(n, int((cap-fee)//1000))
    return dict(n=n, cap=cap, screening=fee, slots=slots, spent=None if slots is None else 1000*slots+fee)


def priority(value, last=False):
    return (-1000 if last else 1000) if value is None else value


def portfolios(pairs, scores):
    for name, arms in (("core", CORE), ("route", ROUTES)):
        keys = [t.key(a) for t,a in pairs if a in arms]
        for subset in ("all", "supported", "last"):
            selected = [k for k in keys if subset != "supported" or not scores[k]["scores"]["missing"]]
            for policy in PRICES:
                if policy in ("shuffle", "flag") and name == "core":
                    continue
                yield name, subset, policy, sorted(selected, key=lambda k: (
                    -priority(scores[k]["scores"][policy], subset=="last"), scores[k]["tie"], k))


def plans(pairs, scores):
    result = []
    for name, subset, policy, order in portfolios(pairs, scores):
        for price in SCHEDULES:
            for q in (5,10,20):
                bill = cost(len(order),policy,q,price)
                result.append(dict(portfolio=name, subset=subset, policy=policy, price=price,
                                   q=q, **bill, buy=order[:bill["slots"] or 0]))
    return result

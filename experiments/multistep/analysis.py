"""Rank before grading, count distinct discoveries and quantify assignment uncertainty."""
from collections import Counter
from dataclasses import asdict
from random import Random
from statistics import fmean

import numpy as np

from experiments.pilot.analysis import interval, verdict
from experiments.pilot.audit import CAPS, SCENARIOS, Evidence, allocate, weakness
from experiments.pilot.design import Effects, gains, qualified
from .search import Block, Continuation, Evaluation, P, ROUTES, difference, prompt

DRAWS = 1000


def artifact(b: Block, c: Continuation) -> str:
    return f"{b.family}/{c.path}"


def fresh(ev: Evaluation, blocks: list[Block], pool: str) -> dict[str, Effects]:
    results = {}
    for block in blocks:
        for c in block.retained.values():
            if pool == "screening" and not qualified(c.effects[c.assigned]):
                continue
            key = artifact(block, c)
            if key not in results:
                marks = ev.evaluate(block.family, prompt(c.path), pool)
                baseline = ev.evaluate(block.family, prompt(""), pool)
                results[key] = difference(marks, baseline)
    return results


def risk(b: Block, c: Continuation, screens: Effects, placebo: str) -> Evidence:
    data = c.effects[c.assigned]
    other = "Z" if c.assigned == "Y" else "Y"
    weak = weakness(data)
    overlap = weak + .25 * (b.baseline[other][0] - b.baseline[c.assigned][0]) / P.batch

    def history(route: str) -> tuple[float, float]:
        timely = [s for bit, s in zip(route, b.peer, strict=True) if bit == "1"]
        relevant = c.assigned == "Y" and bool(timely)
        flag = .01 * len(timely) + .05 * relevant
        extra = .05 * fmean(1 - score[0] / P.batch for score in timely) if relevant else 0
        return overlap + flag, overlap + flag + extra

    simple, traced = history(c.route)
    scores = {"M6": overlap, "M7": traced, "flag": simple, "shuffled": history(placebo)[1]}
    updates = tuple(weakness(tuple(row + more[:i] for row, more in zip(data, screens, strict=True)))
                    - weak for i in range(1, P.screening + 1))
    return Evidence(c.id, Random(f"tie/{P.seed}/{c.id}").random(), scores, updates)


def portfolio(blocks: list[Block], screens: dict[str, Effects]) -> tuple[list[list[Evidence]], dict[int, str]]:
    groups = []
    ids = {}
    for b in blocks:
        permuted = Random(f"shuffle/{P.seed}/{b.family}/{b.number}").sample(ROUTES, 4)
        claims = []
        for route, placebo in zip(ROUTES, permuted, strict=True):
            c = b.retained[route]
            if qualified(c.effects[c.assigned]):
                ids[c.id] = artifact(b, c)
                claims.append(risk(b, c, screens[ids[c.id]], placebo))
        groups.append(claims)
    return groups, ids


def freeze_plans(claims: list[Evidence], ids: dict[int, str]) -> dict:
    priced = {}
    for scenario in SCENARIOS:
        for pct in CAPS:
            for rule in ("M6", "M7"):
                plan = allocate(P, claims, rule, scenario, pct)
                if plan.spent > plan.cap:
                    raise ValueError("Overspent")
                priced[f"{scenario}/{pct}/{rule}"] = dict(**asdict(plan), spent=plan.spent)
    matched = {}
    count = len(claims) // 10
    for rule in ("M6", "flag", "M7", "shuffled"):
        ranked = sorted(claims, key=lambda x: (-x.scores[rule], x.tie))
        unique = {}
        for e in ranked:
            unique.setdefault(ids[e.run_id], e.run_id)
        matched[rule] = [e.run_id for e in ranked[:count]]
        matched[rule + "_unique"] = list(unique.values())[:count]
    return dict(priced=priced, matched=matched)


def grades(sealed: dict[str, Effects]) -> dict:
    result = {}
    for key, rows in sealed.items():
        limits = tuple(map(interval, rows))
        result[key] = dict(gains=gains(rows), bounds=limits, verdict=verdict(limits),
                           finite="pass" if qualified(rows) else "fail")
    return result


def tally(names: list[str], labels: dict) -> dict:
    def counts(values: list[str], kind: str) -> dict:
        return dict(Counter(labels[v][kind] for v in values))
    unique = sorted(set(names))
    return dict(claims=counts(names, "verdict"), distinct=counts(unique, "verdict"),
                finite_claims=counts(names, "finite"), finite_distinct=counts(unique, "finite"),
                artifacts=unique)


def contrast(left: set[str], right: set[str], labels: dict) -> dict:
    # Each unresolved edit contributes only once, even when selected many times.
    coeff = {k: int(k in right) - int(k in left) for k in left | right}
    delta = sum(v for k, v in coeff.items() if labels[k]["verdict"] == "fail")
    unknown = [v for k, v in coeff.items() if labels[k]["verdict"] == "unresolved"]
    return dict(delta=delta, possible=[delta + sum(min(0, v) for v in unknown),
                                      delta + sum(max(0, v) for v in unknown)])


def summarize(blocks: list[Block], groups: list[list[Evidence]], ids: dict[int, str],
              plans: dict, labels: dict) -> dict:
    def names(selected) -> list[str]:
        return [ids[i] for i in selected]

    priced = {k: tally(names(v["selected"]), labels) for k, v in plans["priced"].items()}
    matched = {k: tally(names(v), labels) for k, v in plans["matched"].items()}
    differences = {}
    for scenario in SCENARIOS:
        for pct in CAPS:
            key = f"{scenario}/{pct}"
            a, b = [set(priced[f"{key}/{rule}"]["artifacts"]) for rule in ("M6", "M7")]
            differences[key] = contrast(a, b, labels)

    timing = []
    routes = {}
    for r in ROUTES:
        changed = sum(b.retained[r].path != b.retained["00"].path for b in blocks)
        routes[r] = dict(changed=changed,
                         eligible=sum(b.retained[r].id in ids for b in blocks),
                         sealed_gain=fmean(labels[artifact(b, b.retained[r])]["gains"][0] for b in blocks),
                         reuse_minus_fresh=fmean(gains(b.retained[r].effects["Y"])[0] -
                                                gains(b.retained[r].effects["Z"])[0] for b in blocks))
    for block in blocks:
        timing.append(sum(sign * (gains(c.effects["Y"])[0] - gains(c.effects["Z"])[0])
                          for sign, c in ((1, block.retained["11"]), (-1, block.retained["00"]))))
    repeats = sum(b.repeat_delayed != b.retained["00"].path for b in blocks)

    rng = Random(P.seed)
    strata = [[i for i, b in enumerate(blocks) if b.family == family] for family in P.families]
    time_draws, hit_draws = [], []
    for _ in range(DRAWS):
        sample = [i for group in strata for i in rng.choices(group, k=len(group))]
        time_draws.append(fmean(timing[i] for i in sample))
        claims = [e for i in sample for e in groups[i]]
        hits = [set(names(allocate(P, claims, rule, "existing", 10).selected)) for rule in ("M6", "M7")]
        hit_draws.append(contrast(hits[0], hits[1], labels)["delta"])
    differences["existing/10"]["interval95"] = np.quantile(hit_draws, [.025, .975]).tolist()
    return dict(blocks=len(blocks), continuations=4 * len(blocks), routes=routes,
                changes_on_repeat=repeats, timing=fmean(timing),
                timing_interval95=np.quantile(time_draws, [.025, .975]).tolist(),
                claims=tally(list(ids.values()), labels), priced=priced, matched=matched,
                distinct_M7_minus_M6=differences)

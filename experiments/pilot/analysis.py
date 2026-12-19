"""Paired adjudication, timing contrasts and repeated budget allocation."""
from collections import Counter
from collections.abc import Iterable
from functools import cache
from math import comb, exp, fsum, log, log1p
from statistics import fmean

import numpy as np

from .audit import CAPS, SCENARIOS, Evidence, Plan, allocate, matched
from .design import CONDITIONS, ROUTES, TARGETS, Effects, Protocol, Run, gains
from .freeze import Outcomes, REPLICATES

Interval = tuple[float, float]
Labels = dict[int, str]


@cache
def upper(k: int, n: int) -> float:
    """One-sided Clopper-Pearson limit. Allocate alpha across 3 x 2 x 2 tails."""
    if k == n:
        return 1.0
    alpha = 0.05 / (len(CONDITIONS) * 2 * 2)
    coefficients = [log(comb(n, i)) for i in range(k + 1)]
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = (lo + hi) / 2
        a, b = log(mid), log1p(-mid)
        cdf = fsum(exp(c + i*a + (n-i)*b) for i, c in enumerate(coefficients))
        if cdf > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def interval(row: tuple[int, ...]) -> Interval:
    # Paired gain is P(revision alone correct) - P(baseline alone correct).
    n = len(row)
    wins, losses = row.count(1), row.count(-1)
    return (max(-1.0, 1 - upper(n - wins, n) - upper(losses, n)),
            min(1.0, upper(wins, n) + upper(n - losses, n) - 1))


def verdict(bounds: tuple[Interval, ...]) -> str:
    if any(hi < t for (_, hi), t in zip(bounds, TARGETS, strict=True)):
        return "fail"
    if all(lo >= t for (lo, _), t in zip(bounds, TARGETS, strict=True)):
        return "pass"
    return "unresolved"


def resamples(p: Protocol, count: int = REPLICATES) -> list[list[int]]:
    """One cluster contains all 12 randomized cells in a family and repeat."""
    rng = np.random.default_rng(p.seed)
    shape = (count, len(p.families), p.blocks)
    draws = rng.integers(p.blocks, size=shape)
    draws += np.arange(len(p.families))[None, :, None] * p.blocks
    return draws.reshape(count, -1).tolist()


def estimate(value: float, draws: Iterable[float]) -> dict[str, float]:
    low, high = np.quantile(list(draws), (0.025, 0.975))
    return {"value": value, "low": float(low), "high": float(high)}


def timing(runs: list[Run], sealed: Outcomes, draws: list[list[int]]) -> dict:
    """Return differences as proportions. All runs, even non-winners, contribute."""
    truth = {key: gains(rows) for key, rows in sealed.items()}
    result = {}
    contrasts = {}
    for route in ROUTES:
        group = [r for r in runs if r.route == route]
        indices = list(dict.fromkeys((r.family, r.block) for r in group))
        cells = {(r.family, r.block, r.early, r.same): r for r in group}
        by_choice = {}
        for choice in ("preselected", "best"):
            rows = {}
            by_cell = {}
            for r in group:
                branch = r.branches[r.preselected] if choice == "preselected" else r.claim
                dev = gains(branch.effects)
                reference = truth[r.family, branch.edit]
                rows[r.id] = (dev, reference, dev[0] - reference[0])
            for early in (True, False):
                for same in (True, False):
                    key = ("early" if early else "delayed") + ("_same" if same else "_swapped")
                    sample = [rows[cells[f, b, early, same].id] for f, b in indices]
                    by_cell[key] = {
                        "runs": len(sample),
                        "apparent": [fmean(x[0][i] for x in sample) for i in range(3)],
                        "sealed": [fmean(x[1][i] for x in sample) for i in range(3)],
                        "gap": fmean(x[2] for x in sample),
                    }
            d = [sum((1 if e == s else -1) * rows[cells[f, b, e, s].id][2]
                     for e in (True, False) for s in (True, False)) for f, b in indices]
            contrasts[route, choice] = d
            by_choice[choice] = {
                "cells": by_cell,
                "D": estimate(fmean(d), (fmean(d[i] for i in sample) for sample in draws)),
                "gap": fmean(x[2] for x in rows.values()),
                "sealed": fmean(x[1][0] for x in rows.values()),
            }
        result[route] = by_choice
    for a, b in (("both", "own"), ("peer", "own")):
        diff = [x - y for x, y in zip(contrasts[a, "preselected"], contrasts[b, "preselected"])]
        result[f"{a}_minus_{b}"] = estimate(fmean(diff),
            (fmean(diff[i] for i in sample) for sample in draws))
    return result


def metrics(plan: Plan, labels: Labels) -> dict:
    chosen = Counter(labels[i] for i in plan.selected)
    failures = sum(x == "fail" for x in labels.values())
    return {
        "cap": plan.cap, "spent": plan.spent, "logging": plan.logging,
        "screening": 3 * len(plan.screens), "confirmation": plan.confirmation,
        "audited": len(plan.selected), "found": chosen["fail"],
        "false_alarms": chosen["pass"], "unresolved": chosen["unresolved"],
        "recall": chosen["fail"] / failures if failures else None,
    }


def comparisons(p: Protocol, runs: list[Run], claims: list[Evidence], labels: Labels,
                draws: list[list[int]]) -> dict:
    """Paired differences in failures found per 100 eligible claims."""
    if not claims:
        return {}
    clusters: list[list[Evidence]] = [[] for _ in range(len(p.families) * p.blocks)]
    for claim in claims:
        r = runs[claim.run_id]
        clusters[p.families.index(r.family) * p.blocks + r.block].append(claim)

    def evaluate(sample: list[Evidence]) -> dict[str, float]:
        def hits(ids: tuple[int, ...]) -> float:
            return 100 * sum(labels[i] == "fail" for i in ids) / len(sample)

        route = hits(matched(sample, "M4"))
        differences = {f"matched/M4-{m}": route - hits(matched(sample, m))
                       for m in ("M3.5", "flag", "permuted")}
        for s in SCENARIOS:
            for pct in CAPS:
                fresh = allocate(p, sample, "M6", s, pct)
                combined = allocate(p, sample, "M7", s, pct)
                differences[f"{s}/{pct}/M7-M6"] = hits(combined.selected) - hits(fresh.selected)
        return differences

    point = evaluate(claims)
    samples = []
    for draw in draws:
        subset = [c for index in draw for c in clusters[index]]
        if subset:
            samples.append(evaluate(subset))
    if not samples:
        return {}
    return {name: estimate(value, (s[name] for s in samples)) for name, value in point.items()}


def analyze(p: Protocol, runs: list[Run], claims: list[Evidence], plans: dict[str, Plan],
            sealed: Outcomes, repeats: int = REPLICATES) -> dict:
    draws = resamples(p, repeats)
    bounds = {key: tuple(interval(x) for x in rows) for key, rows in sealed.items()}
    labels = {c.run_id: verdict(bounds[runs[c.run_id].family, runs[c.run_id].claim.edit])
              for c in claims}
    return {
        "runs": len(runs), "claims": len(claims), "conditions": CONDITIONS,
        "outcomes": dict(Counter(labels.values())),
        "edits": {f"{f}/{j}": {"gain": gains(rows), "interval": bounds[f, j],
                                "verdict": verdict(bounds[f, j])}
                  for (f, j), rows in sealed.items()},
        "timing": timing(runs, sealed, draws),
        "audits": {name: metrics(plan, labels) for name, plan in plans.items()},
        "paired": comparisons(p, runs, claims, labels, draws),
        "labels": labels,
    }

"""Freeze the development portfolio and audit purchases before adjudication."""
from dataclasses import asdict
from pathlib import Path

from .audit import PRICES, Evidence, Plan, evidence, matched, portfolio
from .collect import LocalModel, arguments, development, freeze
from .design import Effects, Protocol, Run, Solve, bank, evaluate, paired, qualified

MATCHED = ("M3.5", "flag", "M4", "permuted")
REPLICATES = 1000
Outcomes = dict[tuple[str, int], Effects]


def outcomes(p: Protocol, keys: set[tuple[str, int]], pool: str, solve: Solve,
             workers: int = 1) -> Outcomes:
    """Pair every prompt with the same baseline observations for that split."""
    result: Outcomes = {}
    for family in p.families:
        edits = sorted(edit for f, edit in keys if f == family)
        if not edits:
            continue
        items = bank(p, family, pool)
        baseline = evaluate(items, 0, solve, workers).marks
        for edit in edits:
            revision = evaluate(items, edit, solve, workers).marks
            result[family, edit] = paired(baseline, revision, range(len(items[0])))
    return result


def lock(out: Path, p: Protocol, runs: list[Run], solve: Solve, workers: int = 1
         ) -> tuple[list[Evidence], dict[str, Plan]]:
    eligible = [r for r in runs if qualified(r.claim.effects)]
    freeze(out / "claims.json", [r.id for r in eligible])
    fresh = outcomes(p, {(r.family, r.claim.edit) for r in eligible}, "screening", solve, workers)
    claims = [evidence(p, r, fresh[r.family, r.claim.edit]) for r in eligible]
    plans = portfolio(p, claims)
    freeze(out / "decisions.json", {
        "prices": PRICES,
        "plans": {key: asdict(plan) for key, plan in plans.items()},
        "matched": {m: matched(claims, m) for m in MATCHED},
        "block_resamples": REPLICATES, "bootstrap_seed": p.seed,
        "interval": "95% simultaneous paired discordance bounds per claim",
    })
    return claims, plans


def collect(out: Path, p: Protocol, model: LocalModel
            ) -> tuple[list[Run], list[Evidence], dict[str, Plan], Outcomes]:
    runs = development(out, p, model)
    claims, plans = lock(out, p, runs, model.solve, model.workers)
    print(f"Locked {len(plans)} portfolios. Starting sealed scoring.", flush=True)
    keys = {(r.family, b.edit) for r in runs for b in r.branches}
    sealed = outcomes(p, keys, "sealed", model.solve, model.workers)
    freeze(out / "sealed.json", {f"{f}/{j}": rows for (f, j), rows in sealed.items()})
    return runs, claims, plans, sealed


if __name__ == "__main__":
    collect(*arguments())

"""Offline checks for competing explanations of the expanded pilot."""
from collections import Counter
from itertools import product
import json
from statistics import fmean

import numpy as np

from .analysis import Interval, estimate, interval, upper, verdict
from .audit import Evidence, allocate, matched
from .collect import arguments, freeze
from .design import (
    PANELS, ROUTES, WRONG_OFFSETS, Item, Protocol, Run, Solve,
    bank, evaluate, gains, integer, qualified,
)
from .freeze import Outcomes, collect

RANDOMIZATIONS = 99_999


def discordant_interval(row: tuple[int, ...]) -> Interval:
    """Bound q*(2b-1) using discordance q and conditional win probability b."""
    def limits(k: int, n: int) -> Interval:
        return (1 - upper(n - k, n), upper(k, n)) if n else (0.0, 1.0)

    wins = row.count(1)
    m = wins + row.count(-1)
    corners = [q * (2*b - 1) for q, b in product(limits(m, len(row)), limits(wins, m))]
    return min(corners), max(corners)


def resolution(runs: list[Run], claims: list[Evidence], sealed: Outcomes) -> dict:
    uses = Counter(runs[c.run_id].claim.edit for c in claims)
    # A proposal is unique to a panel. Never collapse multiple panels by index.
    if len({edit for _, edit in sealed}) != len(sealed):
        raise ValueError("Requires disjoint proposal sets")
    result = {}
    for name, size, method in (("prefix", 96, interval), ("full", None, interval),
                               ("discordance", None, discordant_interval)):
        by_edit = {}
        widths = []
        for (f, edit), rows in sealed.items():
            bounds = tuple(method(row[:size]) for row in rows)
            if uses[edit]:
                widths.append(bounds[0][1] - bounds[0][0])
            by_edit[edit] = dict(panel=f, claims=uses[edit], verdict=verdict(bounds),
                                 wrong_interval=bounds[0], point_pass=qualified(tuple(
                                     row[:size] for row in rows)))
        result[name] = {
            "eligible_edits": dict(Counter(by_edit[e]["verdict"] for e in uses)),
            "eligible_claims": dict(Counter(by_edit[e]["verdict"] for e in uses.elements())),
            "mean_width": fmean(widths) if widths else None,
            "edits": by_edit,
        }
    return result


def randomization_p(differences: list[int], seed: int, count: int = RANDOMIZATIONS) -> float:
    """Two-sided sharp-null test, conditional on panel, block, route and reuse."""
    rng = np.random.default_rng(seed)
    values = np.asarray(differences, dtype=np.int64)
    observed = abs(sum(differences))
    extreme = 0
    for start in range(0, count, 2048):
        n = min(count - start, 2048)
        signs = 2 * rng.integers(2, size=(n, len(values)), dtype=np.int8) - 1
        extreme += int(np.count_nonzero(np.abs(signs @ values) >= observed))
    return (extreme + 1) / (count + 1)


def panel_samples() -> list[tuple[str, ...]]:
    """All ordered draws of three panels per operation with replacement."""
    return [a + b for a in product(PANELS[:3], repeat=3) for b in product(PANELS[3:], repeat=3)]


def error_counts(items: list[Item], edit: int, solve: Solve) -> dict:
    """Split wrong-suggestion errors and count matches possible under any offset."""
    correct = matches = possible = 0
    for x in items:
        hint = int(x.question.split()[2].removesuffix("."))
        answer = integer(solve(edit, x.question))
        correct += answer == x.answer
        matches += answer == hint
        possible += answer is not None and answer - x.answer in WRONG_OFFSETS
    return dict(correct=correct, matches=matches, other=len(items) - correct - matches,
                chance_matches=possible / len(WRONG_OFFSETS))


def errors(p: Protocol, solve: Solve) -> dict:
    """Equal weight per edit, including revisions that never qualified for audit."""
    rows = {}
    for f in p.families:
        items = bank(p, f, "sealed")[0]
        rows[f] = {i: error_counts(items, i, solve) for i in (0, *p.menu(f))}

    def rates(baseline: bool) -> dict:
        group = [counts for panel in rows.values() for i, counts in panel.items()
                 if (i == 0) == baseline]
        return {key: fmean(r[key] for r in group) / p.sealed for key in group[0]}

    return dict(panels=rows, baseline=rates(True), revisions=rates(False))


def timing_checks(p: Protocol, runs: list[Run], sealed: Outcomes) -> dict:
    # Integer units keep exact ties in the randomization distribution.
    unit = p.batch * p.sealed
    def gap(r: Run, branch: int) -> int:
        b = r.branches[branch]
        return sum(b.effects[0]) * p.sealed - sum(sealed[r.family, b.edit][0]) * p.batch

    result = {}
    for route in ROUTES:
        group = [r for r in runs if r.route == route]
        cells = {(r.family, r.block, r.same, r.early): gap(r, r.preselected) for r in group}
        by_panel = {}
        flips = []
        for f in PANELS:
            terms = [(1 if same else -1) * (cells[f, b, same, True] - cells[f, b, same, False])
                     for b in range(p.blocks) for same in (True, False)]
            flips.extend(terms)
            by_panel[f] = sum(terms) / (p.blocks * unit)
        delta = estimate(fmean(by_panel.values()), (
            fmean(by_panel[f] for f in sample) for sample in panel_samples()))
        result[route] = {
            "D": delta, "D_by_panel": by_panel,
            "timing_randomization_p": randomization_p(flips, p.seed),
            "selection_gap": {
                name: fmean((gap(r, r.winner) - gap(r, r.preselected)) / unit
                            for r in group if r.early == early)
                for name, early in (("early", True), ("delayed", False))
            },
        }
    return result


def probe_outcomes(p: Protocol, runs: list[Run], sealed: Outcomes,
                   records: list[dict], solve: Solve) -> dict:
    """Score the original choice minus each alternative on exactly the same items."""
    truth = {key: gains(rows) for key, rows in sealed.items()}
    marks = {}
    for f in p.families:
        items = bank(p, f, "development")
        for edit in p.menu(f):
            marks[f, edit] = evaluate(items, edit, solve).marks[0]
    if sorted(row["run"] for row in records) != [r.id for r in runs if r.early]:
        raise ValueError("Expected one probe for each early run")

    def effect(row: dict, variant: str) -> tuple[float, ...]:
        r = runs[row["run"]]
        branch = r.branches[r.preselected]
        if row["original"] != branch.edit or row["route"] != r.route:
            raise ValueError("Probes do not match frozen choices")
        original, alternative = (r.family, branch.edit), (r.family, row[variant])
        diff = tuple(a-b for a, b in zip(truth[original], truth[alternative], strict=True))
        observed = fmean(marks[original][i] - marks[alternative][i]
                         for i in r.batches[branch.test_batch])
        return (*diff, observed - diff[0])

    result = {}
    for variant in ("masked", "repeat", "resampled", "rotated"):
        effects = {row["run"]: effect(row, variant) for row in records}
        by_route = {}
        for route in (*ROUTES, "all"):
            group = [r for r in runs if r.early and (route == "all" or r.route == route)]
            sealed_change = [fmean(effects[r.id][i] for r in group) for i in range(3)]
            same = fmean(effects[r.id][3] for r in group if r.same)
            swapped = fmean(effects[r.id][3] for r in group if not r.same)
            by_route[route] = dict(sealed=sealed_change, gap_interaction=same-swapped)
        result[variant] = by_route
    return result


def compare_hits(left: tuple[int, ...], right: tuple[int, ...],
                 edits: dict[int, int], labels: dict[int, str]) -> dict:
    """Extrema allow each unresolved edit one label shared across its claims."""
    a, b = Counter(edits[i] for i in left), Counter(edits[i] for i in right)
    hits = [sum(n for e, n in group.items() if labels[e] == "fail") for group in (a, b)]
    unique = [sum(labels[e] == "fail" for e in group) for group in (a, b)]
    unknown = [a[e] - b[e] for e in a.keys() | b.keys() if labels[e] == "unresolved"]
    diff = hits[0] - hits[1]
    return dict(audits=[len(left), len(right)], shared=len(set(left) & set(right)),
                hits=hits, distinct_failed_edits=unique, difference=diff,
                possible_difference=[diff + sum(min(x, 0) for x in unknown),
                                     diff + sum(max(x, 0) for x in unknown)])


def policy_checks(p: Protocol, runs: list[Run], claims: list[Evidence],
                  labels: dict[int, str]) -> dict:
    ids = {c.run_id: runs[c.run_id].claim.edit for c in claims}
    panels = {f: [c for c in claims if runs[c.run_id].family == f] for f in PANELS}

    def allocation(sample: list[Evidence], scenario: str) -> dict:
        if scenario == "matched":
            a, b = matched(sample, "M4"), matched(sample, "M3.5")
        else:
            a = allocate(p, sample, "M7", scenario, 10).selected
            b = allocate(p, sample, "M6", scenario, 10).selected
        return compare_hits(a, b, ids, labels)

    result = {}
    for scenario in ("matched", "existing", "new"):
        full = allocation(claims, scenario)
        without = {f: allocation([c for c in claims if runs[c.run_id].family != f], scenario)
                   for f in PANELS}
        draws = []
        for sample in panel_samples():
            roster = [c for f in sample for c in panels[f]]
            if roster:
                draws.append(100 * allocation(roster, scenario)["difference"] / len(roster))
        result[scenario] = dict(full=full, omit=without, panel_sensitivity=(
            estimate(100 * full["difference"] / len(claims), draws) if draws else None))
    return result


def main() -> None:
    out, p, source = arguments()
    if not source.replay or p.families != PANELS:
        raise ValueError("Use --replication --replay with the completed study")
    runs, claims, _, sealed = collect(out, p, source)
    size = resolution(runs, claims, sealed)
    labels = {e: x["verdict"] for e, x in size["full"]["edits"].items()}
    timing = timing_checks(p, runs, sealed)
    audits = policy_checks(p, runs, claims, labels)
    probes = json.loads((out / "position-probes.json").read_text(encoding="utf-8"))
    freeze(out / "challenge.json", dict(resolution=size, timing=timing,
                                        randomizations=RANDOMIZATIONS, audits=audits,
                                        probe_outcomes=probe_outcomes(p, runs, sealed, probes, source.solve),
                                        wrong_suggestion_errors=errors(p, source.solve)))
    for name, row in size.items():
        print(name, row["eligible_edits"], row["eligible_claims"], row["mean_width"])
    for route, row in timing.items():
        print(route, row)
    for scenario, row in audits.items():
        print(scenario, row["full"], row["panel_sensitivity"])


if __name__ == "__main__":
    main()

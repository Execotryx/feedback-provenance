"""Independently repeat and mask the early editor calls without changing the study."""
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from statistics import fmean

from .collect import LocalModel, arguments, freeze
from .design import ROUTES, Protocol, Run, experiment, message


def probe(out: Path, p: Protocol, original: LocalModel, forks: LocalModel) -> dict:
    if not (out / "decisions.json").is_file() or not original.replay:
        raise ValueError("Probes require a frozen study and a read-only original tape")
    calls: list[tuple[str, tuple[int, ...], int]] = []

    def capture(scores: str, menu: tuple[int, ...], seed: int) -> int:
        calls.append((scores, menu, seed))
        return original.edit(scores, menu, seed)

    runs = experiment(p, original.solve, capture)
    freeze(out / "runs.json", [asdict(r) for r in runs])

    def compare(r: Run) -> dict:
        branch = r.preselected
        scores, menu, seed = calls[2*r.id + branch]
        masked = message(r.baseline, branch, (), p.batch)
        if masked == scores:
            raise ValueError("Expected early feedback")
        visible = r.branches[branch].edit
        # Counterbalance probe order. Neither probe sees the other's output.
        conditions = [("repeat", scores), ("masked", masked)]
        if seed % 2:
            conditions.reverse()
        edits = {name: forks.edit(text, menu, seed) for name, text in conditions}
        return dict(run=r.id, route=r.route, panel=r.family, seed=seed, menu=menu,
                    original=visible, **edits)

    pairs = [compare(r) for r in runs if r.early]
    freeze(out / "editor-probes.json", pairs)
    return probe_summary(pairs)


def probe_summary(pairs: list[dict]) -> dict:
    result = {}
    for route in (*ROUTES, "all"):
        group = [r for r in pairs if route == "all" or r["route"] == route]
        if not group:
            continue
        def changed(a: str, b: str) -> int:
            return sum(r[a] != r[b] for r in group)

        excess = [int(r["original"] != r["masked"]) - int(r["original"] != r["repeat"])
                  for r in group]
        result[route] = {
            "n": len(group),
            "repeat_changes": changed("original", "repeat"),
            "mask_changes": changed("original", "masked"),
            "repeat_vs_mask": changed("repeat", "masked"),
            "excess_change_rate": fmean(excess),
            "stable_visible_but_mask_differs": excess.count(1),
            "mask_matches_but_repeat_differs": excess.count(-1),
            "original_choice_positions": dict(Counter(r["menu"].index(r["original"])+1 for r in group)),
        }
    return result


def main() -> None:
    out, p, source = arguments()
    forks = LocalModel(out / "probe-responses.jsonl", source.model, source.replay,
                       port=source.port, edits=source.edits)
    source.replay = True
    try:
        summary = probe(out, p, source, forks)
        freeze(out / "probe-summary.json", summary)
        print(summary)
    finally:
        forks.http.close()


if __name__ == "__main__":
    main()

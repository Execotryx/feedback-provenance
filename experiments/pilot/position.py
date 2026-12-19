"""Exploratory follow-up to the strong preference for the middle menu slot."""
from collections import Counter
import json
from pathlib import Path
from random import Random

from .collect import LocalModel, arguments, freeze
from .design import ROUTES, Protocol, bank, evaluate, experiment, message


def fresh_batches(seed: int, n: int, used: tuple[tuple[int, ...], ...]
                  ) -> tuple[tuple[int, ...], ...]:
    remaining = sorted(set(range(n)).difference(*used))
    size = len(used[0])
    rows = Random(seed).sample(remaining, 2 * size)
    return tuple(rows[:size]), tuple(rows[size:])


def rotate(menu: tuple[int, ...], seed: int) -> tuple[int, ...]:
    offset = 1 + seed % 2
    return menu[offset:] + menu[:offset]


def compare(out: Path, p: Protocol, source: LocalModel, variants: LocalModel) -> list[dict]:
    """Only original development items can reach these additional editor calls."""
    probes = json.loads((out / "editor-probes.json").read_text(encoding="utf-8"))
    runs = experiment(p, source.solve, source.edit)
    marks = {f: evaluate(bank(p, f, "development"), 0, source.solve).marks for f in p.families}
    records = []
    for row in probes:
        r = runs[row["run"]]
        seed, menu = row["seed"], tuple(row["menu"])
        i = r.preselected
        if not r.early or r.branches[i].edit != row["original"] or r.family != row["panel"]:
            raise ValueError("Mismatched original editor decision")
        original = message(r.baseline, i, r.deliveries, p.batch)
        order = rotate(menu, seed)
        rotated = variants.edit(original, order, seed)
        batches = fresh_batches(seed, p.development, r.batches)
        scores = tuple(tuple(sum(col[j] for j in batch) for col in marks[r.family])
                       for batch in batches)
        alternative = message(scores, i, r.deliveries, p.batch)
        resampled = variants.edit(alternative, menu, seed)
        records.append(dict(
            run=r.id, route=r.route, menu=order, rotated=rotated, original=row["original"],
            same_slot=order.index(rotated) == menu.index(row["original"]),
            batches=batches, new_scores=scores, different_message=original != alternative,
            resampled=resampled, repeat=row["repeat"], masked=row["masked"],
        ))
    return records


def summarize(records: list[dict]) -> dict:
    result = {}
    for route in (*ROUTES, "all"):
        rows = [r for r in records if route == "all" or r["route"] == route]
        if not rows:
            continue
        changed = [r for r in rows if r["different_message"]]
        result[route] = {
            "n": len(rows),
            "kept_position": sum(r["same_slot"] for r in rows),
            "kept_instruction": sum(r["rotated"] == r["original"] for r in rows),
            "rotated_positions": dict(Counter(r["menu"].index(r["rotated"])+1 for r in rows)),
            "changed_score_messages": len(changed),
            "choice_changes_on_changed_messages": {
                key: sum(r[key] != r["original"] for r in changed)
                for key in ("repeat", "resampled", "masked")
            },
        }
    return result


if __name__ == "__main__":
    path, protocol, original = arguments()
    followup = LocalModel(path / "position-responses.jsonl", original.model, original.replay,
                          port=original.port, edits=original.edits)
    original.replay = True
    try:
        records = compare(path, protocol, original, followup)
        freeze(path / "position-probes.json", records)
        summary = summarize(records)
        freeze(path / "position-summary.json", summary)
        print(summary)
    finally:
        followup.http.close()

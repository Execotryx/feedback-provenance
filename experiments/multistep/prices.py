"""Explore ranking at equal processing costs without changing the primary purchases."""
import argparse
from dataclasses import asdict, replace
import json
from pathlib import Path

from experiments.pilot.audit import Evidence, allocate
from experiments.recording import record
from .analysis import portfolio, tally
from .search import Block, Continuation, P


def crossed(claims: list[Evidence]) -> dict:
    plans = {}
    for price in ("M6", "M7"):
        for score in ("M6", "flag", "M7", "shuffled"):
            # Only the score varies. Allocation reads the same price and screening rule.
            rows = [replace(c, scores={price: c.scores[score]}) for c in claims]
            plans[f"{price}/{score}"] = asdict(allocate(P, rows, price, "existing", 10))
    return plans


def freeze(root: Path, out: Path, replay: bool) -> tuple[dict, dict[int, str]]:
    """Use only the original development and screening evidence."""
    blocks = []
    for row in json.loads((root / "trajectories.json").read_bytes()):
        row["retained"] = {k: Continuation(**c) for k, c in row["retained"].items()}
        blocks.append(Block(**row))
    decisions = json.loads((root / "decisions.json").read_bytes())
    groups, ids = portfolio(blocks, decisions["screening"])
    if {str(i): key for i, key in ids.items()} != decisions["eligible"]:
        raise ValueError("Claim set changed")
    plans = crossed([claim for group in groups for claim in group])
    for key in ("M6", "M7"):
        reference = decisions["plans"]["priced"][f"existing/10/{key}"]
        same = json.loads(json.dumps(plans[f"{key}/{key}"]))
        if same != {k: v for k, v in reference.items() if k != "spent"}:
            raise ValueError("Original plan changed")
    if not replay:
        out.mkdir(parents=True, exist_ok=False)
    record(out / "plans.json", plans, replay)
    return plans, ids


def run(root: Path, out: Path, mode: str) -> None:
    plans, ids = freeze(root, out, mode != "freeze")
    if mode == "freeze":
        return
    labels = json.loads((root / "adjudication.json").read_bytes())["grades"]
    summary = {k: tally([ids[i] for i in v["selected"]], labels) for k, v in plans.items()}
    record(out / "summary.json", summary, mode == "replay")
    for key, row in summary.items():
        print(key, row["claims"], row["distinct"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("mode", choices=("freeze", "grade", "replay"))
    args = parser.parse_args()
    run(args.root, args.out, args.mode)

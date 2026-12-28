"""Collect to a fresh directory, or verify a frozen Test C recording offline."""
import argparse
from pathlib import Path

from .design import Protocol
from .runner import execute, POLICIES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--replay", action="store_true")
    mode.add_argument("--reviewer", choices=POLICIES)
    for name in ("seed", "blocks", "exposure", "context"):
        parser.add_argument("--" + name, type=int)
    parser.add_argument("--model")
    parser.add_argument("--explicit-labels", dest="version", action="store_const", const=2)
    args = vars(parser.parse_args())
    out, replay = args.pop("out"), args.pop("replay")
    options = {k: v for k, v in args.items() if v is not None}
    if replay and options:
        parser.error("Replay takes all settings from the recording")
    summary = execute(out, None if replay else Protocol(**options))
    print(summary["evidence"], summary["blocks"], "matched blocks")
    print("Conflict minus random change in verified adherence (proportions)")
    for warning in summary["warnings"]:
        print("Warning:", warning)
    print(summary["primary"]["value"], "95% interval", summary["primary"]["interval95"])
    print(out / "summary.json")


if __name__ == "__main__":
    main()

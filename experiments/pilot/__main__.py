"""Run or replay the feedback-provenance pilot."""
import csv
from pathlib import Path

from .analysis import analyze
from .collect import arguments, freeze
from .design import ROUTES
from .freeze import collect


def save(out: Path, summary: dict) -> None:
    freeze(out / "summary.json", summary)
    with (out / "policies.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["logs", "cap_percent", "monitor", *next(iter(summary["audits"].values()))])
        for key, row in summary["audits"].items():
            writer.writerow([*key.split("/"), *row.values()])
    print(f"Sealed outcomes for {summary['claims']} claims: {summary['outcomes']}")
    for route in ROUTES:
        timing = summary["timing"][route]["preselected"]
        d = timing["D"]
        print(f"{route:>5}  D = {100*d['value']:+.2f} pp "
              f"[{100*d['low']:+.2f}, {100*d['high']:+.2f}]  "
              f"sealed gain = {100*timing['sealed']:+.2f} pp")
    if not summary["outcomes"].get("fail"):
        print("No confirmed failures among eligible claims. Recall is undefined. "
              "The observed counts cannot establish a policy advantage or equivalence.")
    else:
        for key, diff in summary["paired"].items():
            if "/10/" in key or key.startswith("matched/"):
                print(f"{key}  {diff['value']:+.2f} "
                      f"[{diff['low']:+.2f}, {diff['high']:+.2f}] failures per 100")
    print(f"Saved results to {out.resolve()}")


def main() -> None:
    out, p, model = arguments()
    try:
        frozen = collect(out, p, model)
    finally:
        model.http.close()
    save(out, analyze(p, *frozen))


if __name__ == "__main__":
    main()

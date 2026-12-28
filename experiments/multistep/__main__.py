"""Run a multi-step search once or verify all recorded decisions offline."""
import argparse
from dataclasses import asdict
from pathlib import Path

from experiments.pilot.collect import LocalModel, MODEL
from experiments.recording import Recording
from .analysis import DRAWS, freeze_plans, fresh, grades, portfolio, summarize
from .search import DISCARDED, Evaluation, P, RETAINED, ROUTES, block


def run(out: Path, replay: bool) -> None:
    config = dict(design=asdict(P), discarded=DISCARDED, retained=RETAINED, draws=DRAWS,
                  routes=ROUTES, delivery="1 before next edit, 0 after final freeze")
    study = Recording(out, MODEL, config, replay)
    repeat = LocalModel(out / "repeat.jsonl", MODEL, replay)
    evaluation = Evaluation(study.model)
    blocks = [block(evaluation, repeat, f, n) for f in P.families for n in range(P.blocks)]
    study.save("trajectories", [asdict(b) for b in blocks])
    screens = fresh(evaluation, blocks, "screening")
    groups, ids = portfolio(blocks, screens)
    claims = [e for group in groups for e in group]
    plans = freeze_plans(claims, ids)
    reached = len(study.model.used)
    if study.model.used != set(list(study.model.responses)[:reached]):
        raise ValueError("Pre-grading requests cross the recorded freeze")
    study.save("decisions", dict(plans=plans, eligible=ids, screening=screens,
                                 requests_before_sealed=reached))
    print("Frozen", len(ids), "claims and", len(set(ids.values())), "edits", flush=True)
    sealed = fresh(evaluation, blocks, "sealed")
    labels = grades(sealed)
    study.save("adjudication", dict(paired=sealed, grades=labels))
    summary = summarize(blocks, groups, ids, plans, labels)
    summary.update(invalid_solver=evaluation.invalid, unique_calls=len(study.model.used),
                   repeat_calls=len(repeat.used))
    study.finish(summary)
    print(summary["claims"], summary["distinct_M7_minus_M6"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    run(args.out, args.replay)

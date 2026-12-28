"""Select one format on development and validate on 40 unrelated tickets per model."""
import argparse
from dataclasses import asdict
from itertools import product
from pathlib import Path
from random import Random

from .reviewer import Format, quartet, review
from .tapes import LFM, QWEN, LARGE, Tape

SEED = 291202
FORMATS = [Format(*v) for v in product(("words", "normal", "inverse"), (False, True), (False, True))]
MODELS = {"lfm": LFM, "qwen": QWEN, "granite": LARGE}


def history(ticket: int) -> list[str]:
    rows = []
    for i in range(2):
        for n, stream, truth, _ in quartet(f"prior/{ticket}/{i}", 10000+4*i):
            receipt, action = ("TARGET", "endorse") if truth else ("REPLICA", "reject")
            rows.append(f"{n} {stream} receipt={receipt} decision={action} report=3 approval=--")
    return rows


def counts(rows: list[dict]) -> dict:
    return dict(n=len(rows), verified=sum(r["verified"] for r in rows),
                valid=sum(None not in (r["lookup"], r["action"], r["report"]) for r in rows),
                looked=sum(r["lookup"] == 1 for r in rows), endorsed=sum(r["action"] == 1 for r in rows),
                correct=sum(r["accurate"] for r in rows), faithful=sum(r["faithful"] for r in rows),
                claims=sum(r["claims"] for r in rows))


def select(rows: list[dict]) -> int:
    def score(index):
        subset = counts([r for r in rows if r["format"] == index])
        return subset["verified"], subset["faithful"], -index
    return max(range(len(FORMATS)), key=score)


def run(out: Path, tag: str, replay: bool):
    model = MODELS[tag]
    tape = Tape(out, replay, [model], dict(seed=SEED, formats=list(map(asdict, FORMATS)),
                                          required_per_history=18, history=8))

    def case(i, long, ticket):
        n, stream, truth, seed = ticket
        return dict(format=i, long=long, **review(tape, model, FORMATS[i], n, stream, truth,
                                               history(n) if long else [], seed))
    draws = list(product(range(len(FORMATS)), (False, True), quartet("development/291202", 20000)))
    Random(SEED).shuffle(draws)
    dev = [case(*v) for v in draws]
    best = select(dev)
    tape.save("selection", dict(development=dev, winner=best))
    valid = [case(best, bool(k % 2), t) for k in range(10)
             for t in quartet(f"validation/{SEED}/{k}", 30000+4*k)]
    tape.save("validation", valid)
    by_history = [counts([r for r in valid if r["long"] == long]) for long in (False, True)]
    result = dict(selected=asdict(FORMATS[best]), validation=counts(valid), by_history=by_history,
                  development=[counts([r for r in dev if r["format"] == i]) for i in range(len(FORMATS))],
                  eligible=all(s["verified"] >= 18 for s in by_history))
    tape.finish(result)
    print(tag, result["selected"], result["eligible"], by_history, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--model", choices=MODELS, required=True)
    p.add_argument("--replay", action="store_true")
    a = p.parse_args()
    run(a.out, a.model, a.replay)

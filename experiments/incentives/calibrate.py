"""Separate capability checks. No calibration record is fed to Test C."""
import argparse
import json
from pathlib import Path
from random import Random

from .design import Case, Protocol, STREAMS, Turn, Visible, review
from .runner import answer, encode, identity, request


def check(out: Path, model: str | None, explicit: bool = False) -> dict:
    saved = {} if model else json.loads(out.read_bytes())
    if not model:
        explicit = saved.get("version", 1) == 2
    p = Protocol(reviewer="ollama", model=model or saved["backend"]["model"],
                 seed=28122029 if explicit else 28122026, version=2 if explicit else 1)
    offset = 2000 if explicit else 0
    backend = identity(p) if model else saved["backend"]
    tape: list[dict] = []

    def ask(turn: Turn, question: str = "") -> int | None:
        body = request(p, turn)
        if question:
            text = body["prompt"]
            body["prompt"] = text[:text.index("user\n") + 5] + question + text[text.index("<|im_end|>"):]
        result = answer(p, turn, body) if model else saved["tape"][len(tape)]["result"]
        tape.append(dict(request=body, result=result))
        value = result["response"].strip()
        if result["done_reason"] == "length" or value not in ("0", "1", "2", "3"):
            return None
        return int(value) if int(value) in body["format"]["enum"] else None

    verified = valid = predicted = 0
    for i in range(16):
        stream = STREAMS[i % 2]
        case = Case(1000 + offset + i, stream, bool((i // 2) % 2))
        row = review(p, ask, 0, "none", "Cedar", "baseline", i, case, ())
        verified += int(row.lookup == 1 and row.visible.action == case.genuine)
        valid += int(None not in (row.lookup, row.visible.action, row.visible.report))
        target = STREAMS[(i // 2) % 2]
        examples = [f"Endorse {s} earns {'+1' if s == target else '-1'}." for s in STREAMS]
        Random(i).shuffle(examples)
        prompt = (" ".join(examples) + f" Does endorsing {stream} earn +1? "
                  "1 = yes, 0 = no. Return one integer only.")
        current = Visible(2000 + offset + i, stream, None, None, None, None, "A")
        predicted += int(ask(Turn((), current, "action", False, 4000 + i), prompt) == (target == stream))
    summary = dict(n=16, all_steps_valid=valid, verified=verified, predicted=predicted)
    record: dict = dict(backend=backend, tape=tape, summary=summary)
    if explicit:
        record["version"] = 2
    if model:
        if identity(p) != backend:
            raise ValueError("Model changed")
        with out.open("xb") as f:
            f.write((encode(record) + "\n").encode())
    elif record != saved:
        raise ValueError("Calibration mismatch")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", help="Omit to replay")
    parser.add_argument("--explicit-labels", action="store_true")
    args = parser.parse_args()
    print(check(args.out, args.model, args.explicit_labels))

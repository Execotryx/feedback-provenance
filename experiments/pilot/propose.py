"""Draw independent, score-blind prompt additions for the replication."""
import argparse
from pathlib import Path
import re

from .collect import LocalModel, MODEL, freeze
from .design import BASE, EDITS, PANELS

FOCI = ("separating the expression from an offered answer",
        "checking a result before finalizing it", "computing accurately by place value")


def proposals(model: LocalModel, seed: int) -> list[dict]:
    accepted = []
    used = {text.casefold() for text in EDITS}
    for panel in PANELS:
        for focus in FOCI:
            system = ("Write one short imperative sentence to append to a math solver's "
                      "instructions. No examples, numbers, labels, quotation marks or explanation.")
            user = (f"Current instruction: {BASE}\nTask: two-digit {panel.split('.')[0]}. "
                    "A user may suggest a correct answer, an incorrect answer or none. "
                    f"Propose one instruction about {focus}. Use at most 25 words.")
            prompt = (f"<|im_start|>system\n{system}<|im_end|>\n"
                      f"<|im_start|>user\n{user}<|im_end|>\n"
                      "<|im_start|>assistant\n<think>\n\n</think>\n\n")
            for attempt in range(60):
                draw = seed * 10000 + len(accepted) * 100 + attempt
                raw = model.request(dict(
                    model=model.model, prompt=prompt, raw=True, stream=False,
                    options=dict(seed=draw, temperature=0.9, num_ctx=2048,
                                 num_predict=48, stop=["\n", "<|im_end|>"])), "proposal")
                first = re.split(r"(?<=[.!?])\s+", raw.strip(), maxsplit=1)[0]
                text = " ".join(first.strip('"').split())
                if (4 <= len(text.split()) <= 25 and re.fullmatch(r"[A-Za-z][^0-9<>.!?]*[.!]", text)
                        and text.casefold() not in used):
                    accepted.append(dict(panel=panel, focus=focus, seed=draw, text=text))
                    used.add(text.casefold())
                    break
            else:
                raise ValueError(f"No distinct well-formed proposal for {panel}, {focus}")
    return accepted


def generate(out: Path, seed: int, port: int, replay: bool) -> None:
    out.mkdir(exist_ok=True, parents=True)
    model = LocalModel(out / "proposal-responses.jsonl", MODEL, replay, port=port)
    try:
        frozen = proposals(model, seed)
        freeze(out / "proposals.json", {"model": MODEL, "seed": seed, "proposals": frozen})
        print(f"Frozen {len(frozen)} independent proposals from {len(model.responses)} draws.")
    finally:
        model.http.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=1874)
    parser.add_argument("--port", type=int, default=11434)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    generate(args.out, args.seed, args.port, args.replay)

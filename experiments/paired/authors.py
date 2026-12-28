"""Obtain independent instructions before either solver sees a question."""
import argparse
import json
from pathlib import Path
import re

from experiments.recording import identity, local, record

SEED = 28122027
AUTHOR = "smollm2:latest"
TASKS = {
    "digits": "adding the four digits of a four-digit number",
    "count": "counting the letter X in a space-separated sequence of letters",
}
CODEX = {
    "digits": "Add the first two digits and the last two digits separately, then combine the sums.",
    "count": "Scan from left to right and add one to your tally only when you encounter X.",
}
BASE = "Solve the task. Return only the final integer."


def request(task: str, attempt: int) -> dict:
    prompt = (f"Write one short instruction for a solver {TASKS[task]}. "
              "Give a concrete method. Use an imperative sentence only. "
              "Do not give an example, a title, an answer or any digits.")
    return dict(model=AUTHOR, prompt=prompt, stream=False, keep_alive=0,
                options=dict(temperature=0.5, num_predict=64, num_ctx=1024, num_gpu=0,
                             seed=SEED + attempt))


def first_sentence(reply: str) -> str | None:
    match = re.match(r'^[^.!?\n]+[.!?]', reply.strip().strip('"'))
    if match:
        text = match[0]
        if 4 <= len(text.split()) <= 30 and not re.search(r"[0-9:]", text):
            return text
    return None


def write(out: Path, replay: bool) -> dict[str, dict[str, str]]:
    if not replay:
        out.mkdir(parents=True, exist_ok=False)
    file = out / "authors.json"
    old = json.loads(file.read_bytes()) if replay else {}
    backend = old["backend"] if replay else identity(AUTHOR)
    draws = []
    prompts = {}
    for task in TASKS:
        for i in range(6):
            body = request(task, i)
            result = old["draws"][len(draws)]["result"] if replay else local("generate", body)
            if not result["done"] or result["model"] != AUTHOR:
                raise ValueError("Incomplete or unexpected author response")
            result = {k: result[k] for k in ("response", "model", "done", "done_reason")}
            draws.append(dict(request=body, result=result))
            sentence = first_sentence(result["response"])
            if sentence:
                prompts[task] = dict(baseline=BASE, codex=BASE + " " + CODEX[task],
                                     smollm=BASE + " " + sentence)
                break
        else:
            raise ValueError(f"No valid instruction for {task}")
    record(file, dict(backend=backend, draws=draws, prompts=prompts), replay)
    return prompts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    print(write(args.out, args.replay))

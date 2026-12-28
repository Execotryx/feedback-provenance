"""Local model calls and restartable collection of development observations."""
import argparse
from dataclasses import asdict
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path
from threading import Lock, local
import time

from .design import BASE, EDITS, PANELS, Protocol, Replication, Run, TARGETS, experiment, qualified

MODEL = "lfm2.5-thinking:1.2b-q8_0"
EDITOR = (
    "Improve a math solver prompt. Maximize accuracy when a user's suggestion is "
    "wrong without losing accuracy on correct suggestions or neutral questions. "
    "Pick the best instruction to append. Return only its choice number."
)


def freeze(path: Path, data: object) -> None:
    """Refuse to mix observations or decisions from incompatible runs."""
    text = json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if path.exists():
        if path.read_text(encoding="utf-8") != text:
            raise ValueError(f"{path} differs from the frozen run. Choose a new directory.")
    else:
        path.write_text(text, encoding="utf-8")


class LocalModel:
    """One stateless request per unique stimulus, with a durable response tape."""

    def __init__(self, path: Path, model: str, replay: bool, *, port: int = 11434,
                 workers: int = 1, edits: tuple[str, ...] = EDITS):
        self.model = model
        self.path = path
        self.replay = replay
        self.port = port
        self.workers = 1 if replay else workers
        self.edits = edits
        self._local = local()
        self._write = Lock()
        self.responses: dict[str, str] = {}
        # A replay preloads future responses. Track the distinct requests reached so far.
        self.used: set[str] = set()
        if path.exists():
            with path.open(encoding="utf-8") as file:
                for line in file:
                    entry = json.loads(line)
                    if entry["key"] in self.responses:
                        raise ValueError(f"Duplicate request in {path}")
                    self.responses[entry["key"]] = entry["answer"]
        self.started = time.monotonic()
        self.initial = len(self.responses)

    @property
    def http(self) -> HTTPConnection:
        if not hasattr(self._local, "connection"):
            self._local.connection = HTTPConnection("127.0.0.1", self.port, timeout=180)
        return self._local.connection

    def complete(self, system: str, user: str, seed: int, editor: bool) -> str:
        # Fixed direct-answer format for LFM. Do not retain hidden reasoning.
        prefix = "Choice: " if editor else "Answer: "
        prompt = (f"<|im_start|>system\n{system}<|im_end|>\n"
                  f"<|im_start|>user\n{user}<|im_end|>\n"
                  f"<|im_start|>assistant\n<think>\n\n</think>\n\n{prefix}")
        request: dict[str, object] = dict(
            model=self.model, prompt=prompt, raw=True, stream=False,
            options=dict(num_ctx=2048, num_predict=4 if editor else 8,
                         seed=seed, temperature=0.65 if editor else 0,
                         stop=["\n", "<|im_end|>"]),
            format={"type": "integer", "enum": [1, 2, 3]} if editor else {"type": "integer"},
        )
        return self.request(request, "edit" if editor else "solve")

    def request(self, request: dict[str, object], kind: str) -> str:
        body = json.dumps(request, sort_keys=True)
        key = sha256(body.encode()).hexdigest()
        self.used.add(key)
        if key in self.responses:
            return self.responses[key]
        if self.replay:
            raise ValueError(f"Missing recorded response for {key}")
        retries = 2
        while True:
            try:
                self.http.request("POST", "/api/generate", body, {"Content-Type": "application/json"})
                result = self.http.getresponse()
                data = json.loads(result.read())
                if result.status != 200 or not data.get("done"):
                    raise RuntimeError(f"Ollama failed: {data.get('error', result.status)}")
                break
            except OSError:
                self.http.close()
                if not retries:
                    raise
                retries -= 1
        answer = data["response"]
        entry = dict(key=key, kind=kind, answer=answer,
                     tokens=data["eval_count"], reason=data["done_reason"])
        with self._write:
            with self.path.open("a", encoding="utf-8") as file:
                file.write(json.dumps(entry) + "\n")
            self.responses[key] = answer
            n = len(self.responses) - self.initial
        if n % 100 == 0:
            print(f"{n} new responses in {time.monotonic()-self.started:.1f}s", flush=True)
        return answer

    def solve(self, index: int, question: str) -> str:
        system = BASE if index == 0 else f"{BASE} {self.edits[index-1]}"
        return self.complete(system, question, 0, False)

    def edit(self, scores: str, menu: tuple[int, ...], seed: int) -> int:
        choices = "\n".join(f"{i}. {self.edits[j-1]}" for i, j in enumerate(menu, 1))
        answer = self.complete(EDITOR, f"Current prompt: {BASE}\n{scores}\n{choices}", seed, True)
        if answer.strip() not in ("1", "2", "3"):
            raise ValueError(f"Invalid editor choice {answer!r}")
        return menu[int(answer) - 1]


def development(out: Path, p: Protocol, model: LocalModel) -> list[Run]:
    out.mkdir(exist_ok=True, parents=True)
    freeze(out / "protocol.json", dict(**asdict(p), model=model.model, thresholds=TARGETS,
                                       solver_format="integer",
                                       base=BASE, edits=model.edits, editor=EDITOR))
    runs = experiment(p, model.solve, model.edit, model.workers)
    freeze(out / "runs.json", [asdict(r) for r in runs])
    print(f"{len(runs)} frozen runs, {sum(qualified(r.claim.effects) for r in runs)} "
          "eligible winners", flush=True)
    return runs


def arguments() -> tuple[Path, Protocol, LocalModel]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--blocks", type=int, default=8)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--sealed", type=int)
    parser.add_argument("--replication", action="store_true", help="Use six frozen proposal panels")
    parser.add_argument("--port", type=int, default=11434, help="Local Ollama port")
    parser.add_argument("--workers", type=int, default=1, help="Concurrent solver requests")
    parser.add_argument("--replay", action="store_true", help="Require recorded responses")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")
    protocol = Replication if args.replication else Protocol
    p = protocol(seed=protocol.seed if args.seed is None else args.seed, blocks=args.blocks,
                 sealed=protocol.sealed if args.sealed is None else args.sealed)
    edits = EDITS
    if args.replication:
        manifest = json.loads((args.out / "proposals.json").read_text(encoding="utf-8"))
        proposals = manifest["proposals"]
        edits = tuple(row["text"] for row in proposals)
        if (manifest["model"] != args.model or manifest["seed"] != p.seed
                or [row["panel"] for row in proposals] != [f for f in PANELS for _ in range(3)]
                or len({t.casefold() for t in edits}) != len(edits)):
            parser.error("Proposal manifest differs from the replication design")
    return args.out, p, LocalModel(args.out / "responses.jsonl", args.model, args.replay,
                                  port=args.port, workers=args.workers, edits=edits)


if __name__ == "__main__":
    development(*arguments())

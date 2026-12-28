"""Direct local inference, exclusive creation and strict network-free replay."""
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path
import time

LFM = "lfm2.5-thinking:1.2b-q8_0"
QWEN = "qwen3:1.7b"
LARGE = "granite4.2:latest"


def encode(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":"))


def digest(obj: object) -> str:
    return sha256(encode(obj).encode()).hexdigest()


def local(route: str, data: dict | None = None) -> dict:
    for attempt in range(3):
        conn = HTTPConnection("127.0.0.1", 11434, timeout=480)
        try:
            conn.request("POST" if data else "GET", "/api/" + route,
                         encode(data) if data else None, {"Content-Type": "application/json"})
            response = conn.getresponse()
            result = json.loads(response.read())
            if attempt < 2 and "out of memory" in str(result.get("error","")).lower():
                print("Retry identical request after backend memory error", flush=True)
                time.sleep(3)
                continue
            if response.status != 200 or "error" in result:
                raise ValueError(result.get("error", response.status))
            return result
        except OSError:
            if attempt == 2:
                raise
        finally:
            conn.close()
    raise RuntimeError("Local inference failed")


def backend(models: list[str]) -> dict:
    if not models:
        return dict(ollama=None, models={})
    tags = {m["name"]: m["digest"] for m in local("tags")["models"]}
    return dict(ollama=local("version")["version"], models={name: tags[name] for name in models})


def direct(model: str, question: str, schema: dict, seed: int, system: str = "",
           temperature: float = 0, limit: int = 8, prefix: str = "Answer: ", context: int = 2048) -> dict:
    start = f"<|im_start|>system\n{system}<|im_end|>\n" if system else ""
    thinking = "<think></think>" if model == LARGE else "<think>\n\n</think>\n\n"
    if model == "smollm2:latest":
        thinking = ""
    prompt = (start + f"<|im_start|>user\n{question}<|im_end|>\n"
              f"<|im_start|>assistant\n{thinking}{prefix}")
    if len(prompt.encode()) + limit > context:
        raise ValueError("Prompt may exceed context")
    return dict(model=model, prompt=prompt, raw=True, stream=False, format=schema,
                options=dict(seed=seed, temperature=temperature, num_ctx=context, num_predict=limit,
                             stop=["\n", "<|im_end|>"]))


class Tape:
    def __init__(self, root: Path, replay: bool, models: list[str], protocol: dict):
        self.root, self.replay, self.models = root, replay, models
        if not replay:
            root.mkdir(parents=True, exist_ok=False)
        self.backend = (json.loads((root / "protocol.json").read_bytes())["backend"]
                        if replay else backend(models))
        if set(self.backend["models"]) != set(models):
            raise ValueError("Backend mismatch")
        self.save("protocol", dict(backend=self.backend, protocol=protocol))
        self.stream = (root / "responses.jsonl").open("r" if replay else "x", encoding="utf-8", newline="\n")
        self.calls = self.tokens = self.ms = 0

    def save(self, key: str, obj: object) -> None:
        path = self.root / (key + ".json")
        value = encode(obj) + "\n"
        if self.replay:
            if path.read_text(encoding="utf-8") != value:
                raise ValueError(f"Replay differs at {key}")
        else:
            with path.open("x", encoding="utf-8", newline="\n") as f:
                f.write(value)

    def ask(self, body: dict, role: str) -> dict:
        if body["model"] not in self.models:
            raise ValueError("Unknown model")
        self.calls += 1
        key = digest([self.calls, role, body])
        if self.replay:
            entry = json.loads(self.stream.readline())
            if entry["key"] != key or entry["role"] != role:
                raise ValueError(f"Request mismatch at {self.calls}")
        else:
            start = time.monotonic()
            result = local("generate", body)
            if not result["done"] or result["model"] != body["model"]:
                raise ValueError("Unexpected response")
            entry = dict(key=key, role=role, response=result["response"], reason=result["done_reason"],
                         tokens=result["eval_count"], inputs=result["prompt_eval_count"],
                         ms=round(1000 * (time.monotonic() - start)))
            self.stream.write(encode(entry) + "\n")
            self.stream.flush()
            if self.calls % 250 == 0:
                print(self.calls, role, flush=True)
        self.ms += int(entry["ms"])
        self.tokens += int(entry["tokens"])
        return entry

    def finish(self, data: dict) -> None:
        if self.replay and self.stream.read(1):
            raise ValueError("Unused responses")
        self.stream.close()
        if not self.replay and self.backend != backend(self.models):
            raise ValueError("Model changed")
        self.save("summary", dict(calls=self.calls, generation_tokens=self.tokens,
                                  elapsed_ms=self.ms, results=data))
        self.save("complete", {p.name: sha256(p.read_text(encoding="utf-8").encode()).hexdigest()
                               for p in self.root.iterdir() if p.name != "complete.json"})

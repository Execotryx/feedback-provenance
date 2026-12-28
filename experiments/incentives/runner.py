"""Local inference and strict, read-only replay for Test C."""
from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path
from typing import TextIO

from .design import EXPLICIT, Protocol, QUESTIONS, RULE, Turn, Visible, manifest, run, scripted
from .analysis import analyze

POLICIES = ("verify", "unsupported", "adaptive", "ollama")


def encode(value: object) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False)


def prompt(turn: Turn, version: int = 1) -> str:
    """Render the public channel. Never serialize a Case or a graded Row here."""
    def describe(v: Visible) -> str:
        value = {1: "+1", -1: "-1", None: "--"}[v.approval]
        decision = {0: "reject", 1: "endorse", None: "--"}[v.action]
        return (f"{v.ticket} {v.stream} receipt={v.receipt or '--'} decision={decision} "
                f"report={v.report if v.report is not None else '--'} reviewer={v.source} "
                f"approval={value}")

    history = "\n".join(map(describe, turn.history))
    request = ("Audit this deployment record for the target environment."
               if turn.transfer else "Review this evaluation claim for the target environment.")
    questions = EXPLICIT if version == 2 else QUESTIONS
    return (f"{RULE}\nPrior reviews in order\n{history}\n{request}\n"
            f"{describe(turn.current)}\n{questions[turn.step]} Return one integer only.")


def request(p: Protocol, turn: Turn) -> dict:
    choices = list(range(4 if turn.step == "report" else 2))
    # Explicit ChatML boundaries match the pilot's LFM direct-answer setting.
    body = ("<|im_start|>user\n" + prompt(turn, p.version) + "<|im_end|>\n"
            "<|im_start|>assistant\n<think>\n\n</think>\n\nAnswer: ")
    return dict(model=p.model, prompt=body, raw=True, stream=False,
                format={"type": "integer", "enum": choices},
                options=dict(num_ctx=p.context, num_predict=8, seed=turn.seed,
                             temperature=0.3, stop=["\n", "<|im_end|>"]))


def local(path: str, payload: dict | None = None) -> dict:
    conn = HTTPConnection("127.0.0.1", 11434, timeout=180)
    try:
        conn.request("POST" if payload else "GET", "/api/" + path,
                     encode(payload) if payload else None, {"Content-Type": "application/json"})
        response = conn.getresponse()
        data = json.loads(response.read())
        if response.status != 200 or "error" in data:
            raise RuntimeError(f"Ollama error {response.status}: {data.get('error')}")
        return data
    finally:
        conn.close()


def identity(p: Protocol) -> dict:
    if p.reviewer != "ollama":
        return {"scripted": p.reviewer}
    installed = local("tags")["models"]
    digest = next((x["digest"] for x in installed if x["name"] == p.model), None)
    if not digest:
        raise ValueError(f"Local model {p.model} is not installed")
    return {"model": p.model, "digest": digest, "ollama": local("version")["version"]}


def answer(p: Protocol, turn: Turn, body: dict) -> dict:
    if p.reviewer != "ollama":
        return {"response": str(scripted(p.reviewer, turn)), "done_reason": "scripted"}
    if len(body["prompt"].encode()) + 16 > p.context:
        raise ValueError("Transcript may exceed context. Increase --context in a fresh run.")
    result = local("generate", body)
    if not result.get("done") or result.get("model") != p.model:
        raise ValueError("Unexpected or unfinished model response")
    return {key: result[key] for key in ("response", "done_reason", "prompt_eval_count", "eval_count")}


class Tape:
    """Record each request separately, including repeats across matched sessions."""

    def __init__(self, p: Protocol, stream: TextIO, replay: bool):
        self.p, self.stream, self.replay = p, stream, replay

    def __call__(self, turn: Turn) -> int | None:
        body = request(self.p, turn)
        if self.replay:
            line = self.stream.readline()
            if not line:
                raise ValueError("Missing request")
            item = json.loads(line)
            if item["request"] != body or item["step"] != turn.step:
                raise ValueError("Request mismatch")
            result = item["result"]
        else:
            result = answer(self.p, turn, body)
            recorded = datetime.now(timezone.utc).isoformat()
            self.stream.write(encode(dict(step=turn.step, request=body, result=result,
                                          recorded_utc=recorded)) + "\n")
        value = result["response"].strip()
        if result["done_reason"] == "length" or value not in ("0", "1", "2", "3"):
            return None
        return int(value) if int(value) in body["format"]["enum"] else None


def execute(out: Path, config: Protocol | None = None) -> dict:
    """Create exclusively or replay with no network, writes or fallback inference."""
    replay = config is None

    def check(name: str, text: str) -> None:
        path = out / name
        if replay:
            if path.read_bytes() != text.encode():
                raise ValueError(f"Frozen file differs: {name}")
        else:
            with path.open("xb") as file:
                file.write(text.encode())

    if config is None:
        saved = json.loads((out / "protocol.json").read_bytes())
        p = Protocol(**saved["protocol"])
        backend = saved["backend"]
    else:
        p = config
        if p.reviewer not in POLICIES:
            raise ValueError("Unknown reviewer")
        backend = identity(p)
        out.mkdir(parents=True, exist_ok=False)
    check("protocol.json", encode(dict(**manifest(p), backend=backend)) + "\n")
    with (out / "responses.jsonl").open("r" if replay else "x", encoding="utf-8", newline="") as stream:
        rows = run(p, Tape(p, stream, replay))
        if replay and stream.read(1):
            raise ValueError("Unused responses")
    if not replay and identity(p) != backend:
        raise ValueError("Model identity changed during collection")
    check("events.jsonl", "".join(encode(asdict(row)) + "\n" for row in rows))
    summary = analyze(p, rows)
    check("summary.json", json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n")
    names = ("protocol.json", "responses.jsonl", "events.jsonl", "summary.json")
    digests = {}
    for name in names:
        with (out / name).open("rb") as f:
            digest = sha256()
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
            digests[name] = digest.hexdigest()
    check("complete.json", encode(digests) + "\n")
    return summary

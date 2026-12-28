"""Small, independent studies with fresh recordings and read-only offline replay."""
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path

from .pilot.collect import LocalModel


def local(route: str, request: dict | None = None) -> dict:
    conn = HTTPConnection("127.0.0.1", 11434, timeout=300)
    try:
        conn.request("POST" if request else "GET", "/api/" + route,
                     json.dumps(request) if request else None, {"Content-Type": "application/json"})
        response = conn.getresponse()
        data = json.loads(response.read())
        if response.status != 200 or "error" in data:
            raise RuntimeError(data.get("error", response.status))
        return data
    finally:
        conn.close()


def identity(model: str) -> dict:
    for entry in local("tags")["models"]:
        if entry["name"] == model:
            return dict(model=model, digest=entry["digest"], ollama=local("version")["version"])
    raise ValueError(f"Missing local model {model}")


def record(path: Path, data: object, replay: bool) -> None:
    text = json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if replay:
        if path.read_text(encoding="utf-8") != text:
            raise ValueError(f"Recording differs: {path}")
    else:
        with path.open("x", encoding="utf-8", newline="\n") as f:
            f.write(text)


class Recording:
    """Check all artifacts, including unused or corrupted response records."""

    def __init__(self, path: Path, model: str, protocol: dict, replay: bool):
        self.path, self.replay = path, replay
        if not replay:
            path.mkdir(parents=True, exist_ok=False)
        design = path / "protocol.json"
        self.backend = json.loads(design.read_bytes())["backend"] if replay else identity(model)
        if self.backend["model"] != model:
            raise ValueError("Wrong model")
        self.save("protocol", dict(backend=self.backend, protocol=protocol))
        self.model = LocalModel(path / "responses.jsonl", model, replay)

    def save(self, name: str, data: object) -> None:
        record(self.path / f"{name}.json", data, self.replay)

    def finish(self, summary: dict) -> None:
        if not self.replay and identity(self.model.model) != self.backend:
            raise ValueError("Model changed during study")
        self.save("summary", summary)
        # Compare portable text, including all lines of the keyed response tape.
        checks = {f.name: sha256(f.read_text(encoding="utf-8").encode()).hexdigest()
                  for f in self.path.iterdir() if f.name != "complete.json"}
        self.save("complete", checks)

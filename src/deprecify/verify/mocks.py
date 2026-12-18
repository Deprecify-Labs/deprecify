"""Start mock APIs inside the sandbox, so tests that call an API run with no key and no
network. Each mock answers from an OpenAPI spec (see `deprecify.mock`)."""

from __future__ import annotations

import json
import shlex
from importlib import resources
from pathlib import Path
from urllib.parse import urlsplit

from deprecify.verify.runner import OUT

# Which environment variables point each SDK at another server, and hold its key.
ENV = {
    "openai": (("OPENAI_BASE_URL", "OPENAI_API_BASE"), "OPENAI_API_KEY"),  # 1.x, then 0.x
    "anthropic": (("ANTHROPIC_BASE_URL",), "ANTHROPIC_API_KEY"),
}
PORT = 4010


def _base(document: dict) -> str:
    paths = [urlsplit(s.get("url", "")).path.rstrip("/") for s in document.get("servers") or []]
    return next((p for p in paths if p), "")


def place(tree: Path, mocks: dict[str, dict]) -> str:
    """Copy the mock server and each spec into `tree`, and return the shell lines that
    start them and set the SDKs' environment variables."""
    folder = tree / OUT / "mock"
    folder.mkdir(parents=True, exist_ok=True)
    for name in ("server.py", "synth.py", "checks.py"):
        (folder / name).write_text(
            (resources.files("deprecify.mock") / name).read_text(encoding="utf-8"), encoding="utf-8"
        )
    lines = []
    for index, (provider, document) in enumerate(sorted(mocks.items())):
        port, spec = PORT + index, f"{OUT}/mock/{provider}.json"
        (tree / spec).write_text(json.dumps(document), encoding="utf-8")
        lines.append(f".venv/bin/python {OUT}/mock/server.py {shlex.quote(spec)} {port} &")
        urls, key = ENV[provider]
        url = shlex.quote(f"http://127.0.0.1:{port}{_base(document)}")
        lines += [f"export {name}={url}" for name in urls] + [f"export {key}=mock"]
    return "\n".join([*lines, "sleep 1"]) + "\n" if lines else ""

"""Saved answers, so nothing is paid for twice and a retired model can still be compared.

One JSON object per line, in a folder that keeps itself out of Git: answers can hold
customers' data. Each line carries a fingerprint of the whole request (model, messages, tools
and settings), so an answer to a different request is never used by mistake.
"""

from __future__ import annotations

import hashlib
import json
import re
import threading
from dataclasses import asdict, fields
from pathlib import Path

from deprecify.compare.model import Answer

NAMES = {f.name for f in fields(Answer)}


def fingerprint(endpoint: str, body: dict, salt: str = "") -> str:
    text = json.dumps([endpoint, body, salt], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()


def private_folder(folder: Path) -> Path:
    """Makes `folder`, with a .gitignore in it that ignores everything there."""
    folder.mkdir(parents=True, exist_ok=True)
    ignore = folder / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n", encoding="utf-8")
    return folder


class Store:
    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self._lock = threading.Lock()
        self._saved: dict[str, list[Answer]] = {}
        for path in sorted(folder.glob("*.jsonl")):
            text = path.read_text(encoding="utf-8", errors="replace")
            for line in text.split("\n"):
                self._read(line)
            if text and not text.endswith("\n"):  # stopped mid-line: the next one starts fresh
                with path.open("a", encoding="utf-8") as file:
                    file.write("\n")

    def _read(self, line: str) -> None:
        try:
            data = json.loads(line)
            answer = Answer(**{k: v for k, v in data["answer"].items() if k in NAMES})
            self._saved.setdefault(data["request"], []).append(answer)
        except (ValueError, KeyError, TypeError, AttributeError):
            return  # half a line, from a run that was stopped while writing

    def get(self, key: str) -> list[Answer]:
        return self._saved.get(key, [])

    def add(self, key: str, model: str, prompt: str, answer: Answer) -> None:
        name = re.sub(r"[^\w.-]+", "-", model).strip(".-") or "model"
        line = json.dumps({"request": key, "model": model, "prompt": prompt,
                           "answer": asdict(answer)}, ensure_ascii=False)  # fmt: skip
        with self._lock:
            self._saved.setdefault(key, []).append(answer)
            path = private_folder(self.folder) / f"{name}.jsonl"
            with path.open("a", encoding="utf-8", errors="replace") as file:
                file.write(line + "\n")

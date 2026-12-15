"""The tasks an agent check sets: from a provider's TOML file, or derived from the spec.

    provider = "openai"
    packages = ["openai"]           # installed in the sandbox the code runs in

    [[task]]
    id = "chat"
    prompt = "Send one chat message to a model and print the reply."
    expect = ["POST /chat/completions"]

Derived tasks ask for one call to each of the spec's first operations that aren't deprecated.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from deprecify.agentcheck.model import Task

METHODS = ("get", "post", "put", "patch", "delete")
OPERATION = re.compile(r"^(GET|POST|PUT|PATCH|DELETE) /\S*$")


@dataclass
class Suite:
    provider: str
    tasks: list[Task]
    packages: list[str] = field(default_factory=list)


def load(path: Path) -> Suite:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    tasks = []
    for raw in data.get("task") or []:
        expect = [str(e) for e in raw.get("expect") or []]
        if not raw.get("id") or not raw.get("prompt") or not expect:
            raise ValueError(f"{path}: each [[task]] needs an id, a prompt and expect")
        if bad := [e for e in expect if not OPERATION.match(e)]:
            raise ValueError(f"{path}: {raw['id']}: expect entries look like 'POST /path': {bad}")
        tasks.append(Task(str(raw["id"]), str(raw["prompt"]), expect))
    if not tasks:
        raise ValueError(f"{path}: no [[task]] entries")
    packages = [str(p) for p in data.get("packages") or []]
    return Suite(str(data.get("provider") or "the API"), tasks, packages)


def derive(document: dict, limit: int = 5) -> Suite:
    """One task per operation, for the spec's first `limit` operations not marked deprecated."""
    tasks = []
    for path, item in (document.get("paths") or {}).items():
        for method in METHODS:
            operation = item.get(method) if isinstance(item, dict) else None
            if not isinstance(operation, dict) or operation.get("deprecated"):
                continue
            name = operation.get("operationId") or f"{method.upper()} {path}"
            what = operation.get("summary") or operation.get("description") or ""
            what = f" ({what.strip().rstrip('.')})" if what.strip() else ""
            prompt = (
                f"Call the API's `{name}` operation once{what}, with valid values for its "
                "required parameters, and print the response."
            )
            slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
            tasks.append(Task(slug, prompt, [f"{method.upper()} {path}"]))
            if len(tasks) == limit:
                break
        if len(tasks) == limit:
            break
    title = (document.get("info") or {}).get("title") or "the API"
    return Suite(title, tasks)

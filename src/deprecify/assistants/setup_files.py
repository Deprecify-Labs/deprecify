"""Write a project's assistant setup: the MCP server entry and the rule, merged into what
is there. A config file that can't be read is left alone and reported, never replaced."""

from __future__ import annotations

import json
from pathlib import Path

from deprecify.assistants.setup import FILES, RULE, SERVER, codex_table

CURSOR_RULE = (
    "---\ndescription: Check models and SDK calls with Deprecify\nalwaysApply: true\n---\n\n"
)


def _json(path: Path) -> str | None:
    data = {}
    if path.exists():
        try:
            data = json.loads(path.read_text() or "{}")
        except ValueError:
            return None
    if not isinstance(data, dict):
        return None
    data.setdefault("mcpServers", {})["deprecify"] = SERVER
    return json.dumps(data, indent=2) + "\n"


def _toml(path: Path) -> str:
    text = path.read_text() if path.exists() else ""
    if "[mcp_servers.deprecify]" in text:
        return text
    return text + ("\n" if text and not text.endswith("\n\n") else "") + codex_table()


def _rule(path: Path, client: str) -> str:
    text = path.read_text() if path.exists() else ""
    if "is_retired" in text:
        return text
    if path.suffix == ".mdc":
        return CURSOR_RULE + RULE
    return text + ("\n" if text and not text.endswith("\n\n") else "") + RULE


def write(client: str, root: Path) -> tuple[list[str], list[str]]:
    """(files written, problems) for one assistant's setup under `root`."""
    config, rules = FILES[client]
    written, problems = [], []
    new = _toml(root / config) if config.endswith(".toml") else _json(root / config)
    for name, text in ((config, new), (rules, _rule(root / rules, client))):
        path = root / name
        if text is None:
            problems.append(f"{name}: not valid JSON, so it was left alone")
            continue
        if not path.exists() or path.read_text() != text:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
            written.append(name)
    return written, problems

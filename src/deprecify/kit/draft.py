"""`deprecify kit init OLD NEW`: a first draft of a provider's kit, from two versions of their
OpenAPI spec. Removed and newly deprecated operations become entries; an operation that kept
its operationId but moved to a new path becomes a url rename. What a spec can't say (the SDK
calls that reach an endpoint, what replaces it) is left as comments for the provider to fill.
"""

from __future__ import annotations

import json
import re
from urllib.parse import urlsplit

from deprecify.openapi import diff_documents
from deprecify.openapi.operations import operations
from deprecify.openapi.refs import Resolver

HEADER = (
    "# A Deprecify migration kit, drafted by `deprecify kit init`. Check every entry before",
    "# you publish it: add the SDK calls that reach each endpoint (symbols.pypi, symbols.npm,",
    "# symbols.maven), say what replaces it, and test it with `deprecify check --kit`.",
)
WIDE = "# The path has a parameter, so this prefix also matches its neighbours: narrow it."
RULES = {"operation-removed": "shutdown", "deprecated-operation-removed": "shutdown",
         "operation-deprecated": "deprecation"}  # fmt: skip


def _ids(document: dict) -> dict[str, str]:
    """operationId -> "METHOD /path"."""
    found = {}
    for key, (path, _, operation) in operations(document, Resolver(document)).items():
        if operation.get("operationId"):
            found[operation["operationId"]] = f"{key.split()[0]} {path}"
    return found


def _host(document: dict) -> str:
    url = next((s.get("url", "") for s in document.get("servers") or [] if s.get("url")), "")
    parts = urlsplit(url)
    return (
        f"https://{parts.netloc}{parts.path.rstrip('/')}"
        if parts.netloc
        else "https://api.example.com"
    )


def draft(old: dict, new: dict, provider: str, source: str) -> str:
    before, after = _ids(old), _ids(new)
    where = {op: name for found in (before, after) for name, op in found.items()}
    host, lines = _host(new or old), [*HEADER, f"provider = {json.dumps(provider)}", ""]
    renames = []
    for change in diff_documents(old, new).changes:
        if change.rule not in RULES:
            continue
        path = change.operation.split(" ", 1)[1]
        name = where.get(change.operation, "")
        moved = after.get(name) if change.rule != "operation-deprecated" else None
        slug = re.sub(r"[^a-z0-9]+", "-", f"{provider} {name or path}".lower()).strip("-")
        prefix = host + path.split("{")[0].rstrip("/")
        title = f"{change.operation} " + (
            "is deprecated" if RULES[change.rule] == "deprecation" else "was removed"
        )
        kind = RULES[change.rule]
        lines += ["[[deprecation]]", f"id = {json.dumps(slug)}", f"title = {json.dumps(title)}",
                  f"kind = {json.dumps(kind)}", f"source = {json.dumps(source)}"]  # fmt: skip
        if change.sunset:
            lines.append(f"sunset = {change.sunset.isoformat()}")
        lines.append(
            f"replacement = {json.dumps(f'{moved}.')}" if moved else '# replacement = "..."'
        )
        lines += [f"symbols.http = [{json.dumps(prefix)}]",
                  f"notes = {json.dumps(f'Matches every URL starting with {prefix}.')}",
                  *([WIDE] if "{" in path else []),
                  '# symbols.pypi = ["..."]  # the SDK calls that reach it', ""]  # fmt: skip
        if moved and moved.split(" ", 1)[1] != path:
            renames.append((slug, path, moved.split(" ", 1)[1]))
    for slug, old_path, new_path in renames:
        lines += ["[[rename]]", f"deprecation = {json.dumps(slug)}",
                  f"url = [{json.dumps(old_path)}, {json.dumps(new_path)}]", ""]  # fmt: skip
    return "\n".join(lines)

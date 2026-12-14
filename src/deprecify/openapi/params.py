"""Parameters (path, query, header, cookie), merged from the path item and the operation."""

from __future__ import annotations

import re
from typing import Any

from deprecify.openapi.refs import Resolver
from deprecify.openapi.schemas import REQUEST, SchemaDiff

Key = tuple[str, str]


def parameters(path: str, item: dict, operation: dict, resolver: Resolver) -> dict[Key, Any]:
    """(location, name) -> parameter. Path parameters are keyed by position, so renaming
    `{id}` to `{charge}` isn't a change."""
    names = re.findall(r"{([^}]+)}", path)
    found: dict[Key, Any] = {}
    for raw in [*(item.get("parameters") or []), *(operation.get("parameters") or [])]:
        param, _ = resolver.resolve(raw)
        if not isinstance(param, dict) or not isinstance(param.get("name"), str):
            continue
        place, name = str(param.get("in", "query")), param["name"]
        found[(place, f"#{names.index(name)}" if place == "path" and name in names else name)] = (
            param
        )
    return found


def _label(key: Key, param: dict) -> str:
    return f"parameter {key[0]}.{param.get('name')}"


def compare_parameters(diff: SchemaDiff, old: dict[Key, Any], new: dict[Key, Any]) -> None:
    for key in sorted(old.keys() - new.keys()):
        if key[0] != "path":  # a path change is already a different operation
            diff.add("parameter-removed", _label(key, old[key]))
    for key in sorted(new.keys() - old.keys()):
        required = new[key].get("required") is True
        diff.add("required-parameter-added" if required else "parameter-added",
                 _label(key, new[key]))  # fmt: skip
    for key in sorted(old.keys() & new.keys()):
        a, b, label = old[key], new[key], _label(key, new[key])
        if b.get("required") is True and a.get("required") is not True:
            diff.add("parameter-now-required", label)
        if b.get("deprecated") is True and a.get("deprecated") is not True:
            diff.add("parameter-deprecated", label)
        if "schema" in a and "schema" in b:
            diff.compare(a["schema"], b["schema"], REQUEST, label)

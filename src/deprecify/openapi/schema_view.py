"""One shape for a JSON Schema node, whatever OpenAPI 3.0 or 3.1 spelling it uses.

`nullable: true` and `type: [x, "null"]` both give types {x, "null"}; `const` is a
one-value enum; `allOf` members are merged; `oneOf` and `anyOf` members become
variants, named by their $ref, their title or the `type` value they fix.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from deprecify.openapi.refs import Resolver


@dataclass
class View:
    node: Any = None  # the resolved schema, so each pair is compared once
    types: frozenset[str] = frozenset()  # empty: any type
    enum: tuple | None = None
    properties: dict[str, Any] = field(default_factory=dict)
    required: frozenset[str] = frozenset()
    items: Any = None
    variants: dict[str, Any] = field(default_factory=dict)
    deprecated: bool = False


def _types(node: dict) -> set[str]:
    declared = node.get("type")
    types = {declared} if isinstance(declared, str) else set(declared or ())
    if node.get("nullable") is True:
        types.add("null")
    return types


def _variant_name(member: Any, resolver: Resolver, index: int) -> str:
    resolved, name = resolver.resolve(member)
    if name:
        return name
    if isinstance(resolved, dict):
        if isinstance(resolved.get("title"), str):
            return resolved["title"]
        fixed = (resolved.get("properties") or {}).get("type")
        if isinstance(fixed, dict) and "const" in fixed:
            return str(fixed["const"])
    return f"variant {index + 1}"


def view(node: Any, resolver: Resolver, depth: int = 0) -> View:
    node, _ = resolver.resolve(node)
    if not isinstance(node, dict):
        return View(node)
    result = View(node, frozenset(_types(node)), deprecated=node.get("deprecated") is True)
    if "const" in node:
        result.enum = (node["const"],)
    elif isinstance(node.get("enum"), list):
        result.enum = tuple(node["enum"])
    result.properties = dict(node.get("properties") or {})
    result.required = frozenset(node.get("required") or ())
    result.items = node.get("items")
    for member in node.get("allOf") or () if depth < 8 else ():
        part = view(member, resolver, depth + 1)
        result.types = result.types or part.types
        result.enum = result.enum if result.enum is not None else part.enum
        result.properties = {**part.properties, **result.properties}
        result.required |= part.required
    members = (node.get("oneOf") or []) + (node.get("anyOf") or [])
    result.variants = {_variant_name(m, resolver, i): m for i, m in enumerate(members)}
    return result

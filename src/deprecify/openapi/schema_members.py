"""Compare the parts of two object schemas: their properties and their variants."""

from __future__ import annotations

from typing import TYPE_CHECKING

from deprecify.openapi.schema_view import View, view

if TYPE_CHECKING:
    from deprecify.openapi.schemas import SchemaDiff


def _child(where: str, name: str) -> str:
    return f"{where}.{name}" if ":" in where else f"{where}: {name}"


def compare_members(diff: SchemaDiff, a: View, b: View, side: str, where: str, depth: int):
    request = side == "request"
    for name in sorted(set(a.properties) - set(b.properties)):
        diff.add(f"{side}-property-removed", _child(where, name))
    for name in sorted(set(b.properties) - set(a.properties)):
        required = request and name in b.required
        diff.add("required-property-added" if required else f"{side}-property-added",
                 _child(where, name))  # fmt: skip
    for name in sorted(set(a.properties) & set(b.properties)):
        here = _child(where, name)
        if request and name in b.required and name not in a.required:
            diff.add("property-now-required", here)
        if not request and name in a.required and name not in b.required:
            diff.add("response-property-now-optional", here)
        newly = view(b.properties[name], diff.new).deprecated
        if newly and not view(a.properties[name], diff.old).deprecated:
            diff.add("property-deprecated", here)
        diff.compare(a.properties[name], b.properties[name], side, here, depth + 1)
    if a.variants and b.variants:
        gone, new = set(a.variants) - set(b.variants), set(b.variants) - set(a.variants)
        for name in sorted(gone if request else ()):
            diff.add("request-variant-removed", where, variant=f"`{name}`")
        for name in sorted(new if not request else ()):
            diff.add("response-variant-added", where, variant=f"`{name}`")
        for name in sorted(set(a.variants) & set(b.variants)):
            diff.compare(a.variants[name], b.variants[name], side, f"{where} ({name})", depth + 1)

"""Follow `$ref` pointers inside one document ("#/components/schemas/Charge")."""

from __future__ import annotations

from typing import Any


class Resolver:
    """Resolves local references. External ones ("other.yaml#/...") resolve to {}."""

    def __init__(self, document: dict[str, Any]) -> None:
        self.document = document

    def pointer(self, ref: str) -> Any:
        if not ref.startswith("#/"):
            return {}
        node: Any = self.document
        for part in ref[2:].split("/"):
            key = part.replace("~1", "/").replace("~0", "~")
            if isinstance(node, dict) and key in node:
                node = node[key]
            elif isinstance(node, list) and key.isdigit() and int(key) < len(node):
                node = node[int(key)]
            else:
                return {}
        return node

    def resolve(self, node: Any) -> tuple[Any, str]:
        """(the node with every leading $ref followed, the last reference's name or "")."""
        name, seen = "", set()
        while isinstance(node, dict) and isinstance(node.get("$ref"), str):
            ref = node["$ref"]
            if ref in seen:
                return {}, name  # a reference that points back to itself
            seen.add(ref)
            name = ref.rsplit("/", 1)[-1]
            node = self.pointer(ref)
        return node, name

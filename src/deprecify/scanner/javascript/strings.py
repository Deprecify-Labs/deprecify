"""Layer 3: the value of string expressions, for raw HTTP URLs."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.scanner.javascript.bindings import Text
from deprecify.scanner.javascript.constants import (
    WRAPPERS,
)
from deprecify.scanner.javascript.resolve import Resolver
from deprecify.scanner.javascript.syntax import (
    named,
    node_text,
    operands,
    property_name,
    string_value,
    unwrap,
)


class Strings(Resolver):
    def _static_string(self, node: Node | None) -> str | None:
        """Best-effort value of a string expression; a known prefix is enough for URLs."""
        if node is None:
            return None
        kind = node.type
        if kind == "string":
            return string_value(node)
        if kind == "template_string":
            text = ""
            for child in node.children:
                if child.type in ("string_fragment", "escape_sequence"):
                    text += node_text(child)
                elif child.type == "template_substitution":
                    inner = named(child)
                    part = self._static_string(inner[0]) if inner else None
                    if part is None:
                        return text or None
                    text += part
            return text
        if kind == "identifier":
            binding = self._lookup(node_text(node))
            return binding.value if isinstance(binding, Text) else None
        if kind == "member_expression":
            obj = node.child_by_field_name("object")
            if obj is not None and obj.type == "this":
                attrs = self._this_attrs()
                binding = attrs.get(property_name(node) or "") if attrs is not None else None
                return binding.value if isinstance(binding, Text) else None
            return None
        if kind == "binary_expression":
            operator = node_text(node.child_by_field_name("operator"))
            if operator == "+":  # stop at the first part that isn't known
                parts = operands(node)
                text = self._static_string(parts[0])
                if text is None:
                    return None
                for part in parts[1:]:
                    value = self._static_string(part)
                    if value is None:
                        break
                    text += value
                return text
            if operator in ("||", "??"):  # process.env.BASE_URL ?? "https://..."
                left = self._static_string(node.child_by_field_name("left"))
                return (
                    left
                    if left is not None
                    else self._static_string(node.child_by_field_name("right"))
                )
            return None
        if kind == "ternary_expression":
            return self._static_string(
                node.child_by_field_name("consequence")
            ) or self._static_string(node.child_by_field_name("alternative"))
        if kind in WRAPPERS:
            return self._static_string(unwrap(node))
        return None

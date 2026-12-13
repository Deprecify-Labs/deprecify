"""Layer 5: what a value is: elements handed to lambdas, strings, declarations."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.scanner.java.bindings import Binding, Sdk, Text
from deprecify.scanner.java.containers import (
    NEW_ELEMENTS,
    SAME_ELEMENTS,
)
from deprecify.scanner.java.resolve import Resolver
from deprecify.scanner.java.syntax import named, node_text, operands


class Values(Resolver):
    def _element_of(self, node: Node | None) -> Sdk | None:
        """What a lambda on `node` is handed: `matches` -> EmbeddingMatch, or for an SDK
        result of unknown type, `client.getProperties()[]` ("the value it delivers")."""
        if node is None:
            return None
        container = self._container(node)
        if container is not None:
            return container.element
        if node.type == "parenthesized_expression":
            children = named(node)
            return self._element_of(children[0]) if children else None
        if node.type == "method_invocation":
            name = node_text(node.child_by_field_name("name"))
            obj = node.child_by_field_name("object")
            if name in SAME_ELEMENTS and obj is not None:
                return self._element_of(obj)
            if name in NEW_ELEMENTS:
                return None
        value = self._resolve(node)
        if value is None:
            return None
        if value.element is not None:
            return value.element
        return Sdk(value.api, value.symbol + "[]", derived=True)

    def _static_string(self, node: Node | None) -> str | None:
        """Best-effort value of a string expression; a known prefix is enough for URLs."""
        if node is None:
            return None
        kind = node.type
        if kind == "string_literal":
            return "".join(
                node_text(c)
                for c in node.children
                if c.type in ("string_fragment", "multiline_string_fragment", "escape_sequence")
            )
        if kind == "identifier":
            binding = self._lookup(node_text(node))[1]
            return binding.value if isinstance(binding, Text) else None
        if kind == "field_access":
            obj = node.child_by_field_name("object")
            if obj is not None and obj.type == "this":
                binding = self._field(node_text(node.child_by_field_name("field")))
                return binding.value if isinstance(binding, Text) else None
            return None
        if kind == "binary_expression" and node_text(node.child_by_field_name("operator")) == "+":
            parts = operands(node)  # stop at the first part that isn't known
            text = self._static_string(parts[0])
            if text is None:
                return None
            for part in parts[1:]:
                value = self._static_string(part)
                if value is None:
                    break
                text += value
            return text
        if kind == "parenthesized_expression":
            children = named(node)
            return self._static_string(children[0]) if children else None
        return None

    def _declared(self, type_node: Node | None, value: Node | None) -> Binding:
        """What a declaration binds.

        A declared type is the truth: `String s = sdk.call()` holds a String, not an
        SDK object. Only `var` takes its meaning from the value.
        """
        declared = self._declared_binding(type_node)
        if declared is not None:
            return declared
        text = self._static_string(value)
        if text is not None:
            return Text(text)
        if value is not None and (type_node is None or node_text(type_node) == "var"):
            return self._container(value) or self._resolve(value)
        return None

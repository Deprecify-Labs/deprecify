"""Layer 4: what a value or a type annotation binds a name to."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.scanner.javascript.bindings import Binding, Sdk, Text, member_of
from deprecify.scanner.javascript.constants import (
    WRAPPERS,
)
from deprecify.scanner.javascript.strings import Strings
from deprecify.scanner.javascript.syntax import (
    named,
    node_text,
    unwrap,
)


class Values(Strings):
    def _value_binding(self, node: Node | None) -> Binding:
        if node is None:
            return None
        kind = node.type
        if kind in WRAPPERS:
            return self._value_binding(unwrap(node))
        if kind == "ternary_expression":
            first = self._value_binding(node.child_by_field_name("consequence"))
            if isinstance(first, Sdk):
                return first
            return self._value_binding(node.child_by_field_name("alternative"))
        if kind == "binary_expression" and node_text(node.child_by_field_name("operator")) in (
            "||",
            "??",
            "&&",
        ):
            left = self._value_binding(node.child_by_field_name("left"))
            if isinstance(left, Sdk):
                return left
            right = self._value_binding(node.child_by_field_name("right"))
            if isinstance(right, Sdk):
                return right
        resolved = self._resolve(node)
        if resolved is not None:
            return resolved
        text = self._static_string(node)
        return Text(text) if text is not None else None

    def _type_binding(self, node: Node | None) -> Sdk | None:
        """`client: OpenAI`, `OpenAI | null` and `Stripe.Customer` mean an SDK object."""
        if node is None:
            return None
        kind = node.type
        if kind in ("type_annotation", "parenthesized_type"):
            children = named(node)
            return self._type_binding(children[0]) if children else None
        if kind == "union_type":
            for child in named(node):
                binding = self._type_binding(child)
                if binding:
                    return binding
            return None
        if kind == "generic_type":
            return self._type_binding(node.child_by_field_name("name"))
        if kind in ("type_identifier", "nested_type_identifier", "identifier"):
            head, *rest = node_text(node).split(".")
            binding = self._lookup(head)
            if not isinstance(binding, Sdk):
                return None
            for part in rest:
                binding = member_of(binding, part)
            if isinstance(binding, Sdk):
                return Sdk(binding.api, binding.symbol + "()")
        return None

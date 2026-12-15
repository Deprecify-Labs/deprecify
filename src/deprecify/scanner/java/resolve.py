"""Layer 4: resolve expressions to SDK symbols, and to containers of SDK objects."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.scanner.java.bindings import Container, Sdk, instance
from deprecify.scanner.java.containers import (
    ELEMENT_ACCESSORS,
    SAME_ELEMENTS,
)
from deprecify.scanner.java.own import own_return
from deprecify.scanner.java.syntax import named, node_text
from deprecify.scanner.java.types import Types


class Resolver(Types):
    def _container(self, node: Node | None) -> Container | None:
        """The container an expression evaluates to, e.g. `matches` or `matches.stream()`."""
        if node is None:
            return None
        if node.type == "parenthesized_expression":
            children = named(node)
            return self._container(children[0]) if children else None
        if node.type == "identifier":
            found, binding = self._lookup(node_text(node))
            return binding if found and isinstance(binding, Container) else None
        if node.type == "field_access":
            obj = node.child_by_field_name("object")
            if obj is not None and obj.type == "this":
                binding = self._field(node_text(node.child_by_field_name("field")))
                return binding if isinstance(binding, Container) else None
            return None
        if node.type == "method_invocation":
            name = node_text(node.child_by_field_name("name"))
            obj = node.child_by_field_name("object")
            if name not in SAME_ELEMENTS or obj is None:
                return None
            inner = self._container(obj)
            if inner is not None:
                return inner
            value = self._resolve(obj)  # streamResponse.stream(), with a typed element
            return Container(value.element) if value is not None and value.element else None
        return None

    def _resolve(self, node: Node | None) -> Sdk | None:
        """Resolve an expression to an SDK symbol. `()` marks an instance or call result."""
        if node is None:
            return None
        kind = node.type
        if kind == "identifier":
            name = node_text(node)
            found, binding = self._lookup(name)
            if found:
                return binding if isinstance(binding, Sdk) else None
            return self.types.get(name) or self.static_imports.get(name) or self._wildcard(name)
        if kind == "parenthesized_expression":
            children = named(node)
            return self._resolve(children[0]) if children else None
        if kind == "cast_expression":
            return instance(self._type(node.child_by_field_name("type"))) or self._resolve(
                node.child_by_field_name("value")
            )
        if kind == "field_access":
            obj = node.child_by_field_name("object")
            name = node_text(node.child_by_field_name("field"))
            if obj is None:
                return None
            if obj.type == "this":
                binding = self._field(name)
                return binding if isinstance(binding, Sdk) else None
            if obj.type == "super":
                return None
            base = self._resolve(obj)
            if base is not None:
                return Sdk(base.api, f"{base.symbol}.{name}")
            return self._qualified(node)
        if kind == "method_invocation":
            obj = node.child_by_field_name("object")
            name = node_text(node.child_by_field_name("name"))
            owned = own_return(self, obj, name)  # one of the project's own methods
            if owned is not None and (api := self._match(owned)) is not None:
                return Sdk(api, owned + "()")
            if obj is None:  # a statically imported method
                return instance(self.static_imports.get(name))
            container = self._container(obj)
            if container is not None:  # matches.get(0) is an element; matches.size() isn't SDK
                return container.element if name in ELEMENT_ACCESSORS else None
            base = self._resolve(obj)
            if base is None:
                return None
            return Sdk(base.api, f"{base.symbol}.{name}()", derived=True)
        if kind == "object_creation_expression":
            return instance(self._type(node.child_by_field_name("type")))
        return None

"""Layer 2: resolve expressions and type names to SDK symbols."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.known_apis import match_npm_import
from deprecify.scanner.javascript.base import Base
from deprecify.scanner.javascript.bindings import Sdk, member_of
from deprecify.scanner.javascript.constants import (
    WRAPPERS,
)
from deprecify.scanner.javascript.syntax import (
    named,
    node_text,
    property_name,
    string_value,
    unwrap,
)


class Resolver(Base):
    def _module_call(self, node: Node) -> Sdk | None:
        """`require("openai")` or `import("openai")`: the package itself."""
        if node.type != "call_expression":
            return None
        function = node.child_by_field_name("function")
        if function is None:
            return None
        if function.type != "import" and not (
            function.type == "identifier" and node_text(function) == "require"
        ):
            return None
        args = named(node.child_by_field_name("arguments"))
        specifier = string_value(args[0]) if args else None
        api = match_npm_import(specifier) if specifier else None
        return Sdk(api, specifier) if api is not None and specifier else None

    def _resolve(self, node: Node | None) -> Sdk | None:
        """Resolve an expression such as `client.chat.completions` to an SDK symbol."""
        if node is None:
            return None
        kind = node.type
        if kind == "identifier":
            binding = self._lookup(node_text(node))
            return binding if isinstance(binding, Sdk) else None
        if kind in WRAPPERS:
            return self._resolve(unwrap(node))
        if kind == "sequence_expression":  # (0, core_1.safeJSON)(x) in compiled TypeScript
            children = named(node)
            return self._resolve(children[-1]) if children else None
        if kind in ("member_expression", "subscript_expression"):
            name = property_name(node)
            obj = node.child_by_field_name("object")
            if name is None or obj is None:
                return None
            if obj.type == "this":
                attrs = self._this_attrs()
                binding = attrs.get(name) if attrs is not None else None
                return binding if isinstance(binding, Sdk) else None
            member = member_of(self._resolve(obj), name)
            return member if isinstance(member, Sdk) else None
        if kind == "call_expression":
            module = self._module_call(node)
            if module is not None:
                return module
            base = self._resolve(node.child_by_field_name("function"))
            return Sdk(base.api, base.symbol + "()") if base else None
        if kind == "new_expression":
            base = self._resolve(node.child_by_field_name("constructor"))
            return Sdk(base.api, base.symbol + "()") if base else None
        return None

    def _record_types(self, node: Node | None) -> None:
        """Record qualified SDK type names such as `Anthropic.Beta.BetaMessage` as references.

        A bare `OpenAI` type is already covered by its import.
        """
        stack = [node] if node is not None else []
        while stack:
            current = stack.pop()
            module = self._module_call(current)  # import("openai").OpenAI, in a type
            if module is not None:
                self._add(module.api, current, f'import("{module.symbol}")', "import")
                continue
            if current.type == "nested_type_identifier":
                head, *rest = node_text(current).split(".")
                binding = self._lookup(head)
                for part in rest:
                    binding = member_of(binding, part)
                if isinstance(binding, Sdk):
                    self._reference(binding.api, current, binding.symbol)
                continue
            stack.extend(named(current))

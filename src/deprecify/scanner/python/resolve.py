"""Layer 2: turn expressions into SDK symbols and string constants."""

from __future__ import annotations

import ast

from deprecify.scanner.python.base import Base
from deprecify.scanner.python.bindings import Namespace, Sdk, Text
from deprecify.scanner.python.syntax import dotted


class Resolver(Base):
    def _resolve(self, node: ast.AST) -> Sdk | None:
        """Resolve an expression such as `client.chat.completions` to an SDK symbol."""
        parts = dotted(node)
        if not parts:
            return None
        head = parts[0]
        bare = head.removesuffix("()")

        if len(parts) > 1 and head == bare:
            attrs = self._self_attrs(bare)
            if attrs is not None:
                binding = attrs.get(parts[1].removesuffix("()"))
                if not isinstance(binding, Sdk):
                    return None
                symbol = binding.symbol + ("()" if parts[1].endswith("()") else "")
                return Sdk(binding.api, ".".join([symbol, *parts[2:]]))

        binding = self._lookup(bare)
        if isinstance(binding, Sdk):
            symbol = binding.symbol + ("()" if head.endswith("()") else "")
            return Sdk(binding.api, ".".join([symbol, *parts[1:]]))
        if isinstance(binding, Namespace) and head == bare:
            plain = [part.removesuffix("()") for part in parts]
            for module in sorted(binding.modules, key=len, reverse=True):
                prefix = module.split(".")
                if plain[: len(prefix)] == prefix:
                    return Sdk(binding.modules[module], ".".join(parts))
        return None

    def _static_string(self, node: ast.AST | None) -> str | None:
        """Best-effort value of a string expression; a known prefix is enough for URLs."""
        if isinstance(node, ast.Constant):
            return node.value if isinstance(node.value, str) else None
        if isinstance(node, ast.Name):
            binding = self._lookup(node.id)
            return binding.value if isinstance(binding, Text) else None
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            attrs = self._self_attrs(node.value.id)
            binding = attrs.get(node.attr) if attrs is not None else None
            return binding.value if isinstance(binding, Text) else None
        if isinstance(node, ast.JoinedStr):
            text = ""
            for value in node.values:
                part = (
                    self._static_string(value.value)
                    if isinstance(value, ast.FormattedValue)
                    else self._static_string(value)
                )
                if part is None:
                    return text or None
                text += part
            return text
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            left = self._static_string(node.left)
            if left is None:
                return None
            return left + (self._static_string(node.right) or "")
        if isinstance(node, ast.Call) and node.args:  # urljoin(BASE, "/v1/x")
            name = dotted(node.func)
            if name and name[-1] == "urljoin":
                return self._static_string(node.args[0])
        return None

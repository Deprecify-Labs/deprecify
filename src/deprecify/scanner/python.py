"""Find where Python code uses known API SDKs, by walking the syntax tree.

v0.1 resolves:
  * imports:           import stripe / import openai as oa / from stripe import Charge
  * direct calls:      stripe.Charge.create(...)
  * client variables:  client = OpenAI(); client.chat.completions.create(...)

It does not follow values across functions or modules yet. Anything it can't
resolve is skipped rather than guessed.
"""

from __future__ import annotations

import ast

from deprecify.known_apis import KnownApi, match_import
from deprecify.models import CallSite


def _dotted(node: ast.AST) -> list[str] | None:
    """`a.b.c` -> ["a", "b", "c"]; anything that isn't a plain name chain -> None."""
    parts: list[str] = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return list(reversed(parts))
    if isinstance(node, ast.Call):  # e.g. OpenAI().chat.completions.create
        inner = _dotted(node.func)
        if inner is None:
            return None
        inner[-1] += "()"
        return inner + list(reversed(parts))
    return None


class _Visitor(ast.NodeVisitor):
    def __init__(self, file: str) -> None:
        self.file = file
        # local name -> (known api, fully qualified symbol)
        self.names: dict[str, tuple[KnownApi, str]] = {}
        self.sites: list[tuple[KnownApi, CallSite]] = []

    def _add(self, api: KnownApi, line: int, symbol: str) -> None:
        self.sites.append((api, CallSite(self.file, line, symbol)))

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            api = match_import(alias.name)
            if api:
                local = alias.asname or alias.name.split(".")[0]
                target = alias.name if alias.asname else alias.name.split(".")[0]
                self.names[local] = (api, target)
                self._add(api, node.lineno, f"import {alias.name}")

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module is None or node.level:
            return
        api = match_import(node.module)
        if api:
            for alias in node.names:
                self.names[alias.asname or alias.name] = (api, f"{node.module}.{alias.name}")
                self._add(api, node.lineno, f"from {node.module} import {alias.name}")

    def _resolve(self, node: ast.AST) -> tuple[KnownApi, str] | None:
        parts = _dotted(node)
        if not parts:
            return None
        head = parts[0]
        bare = head.removesuffix("()")
        if bare not in self.names:
            return None
        api, qualified = self.names[bare]
        if head.endswith("()"):
            qualified += "()"
        return api, ".".join([qualified, *parts[1:]])

    def visit_Assign(self, node: ast.Assign) -> None:
        # client = OpenAI(...)  ->  remember `client` as `openai.OpenAI()`
        if isinstance(node.value, ast.Call):
            resolved = self._resolve(node.value.func)
            if resolved:
                api, symbol = resolved
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        self.names[target.id] = (api, symbol + "()")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        resolved = self._resolve(node.func)
        if resolved:
            api, symbol = resolved
            self._add(api, node.lineno, symbol)
        self.generic_visit(node)


def scan_source(source: str, file: str) -> list[tuple[KnownApi, CallSite]]:
    """Return (api, call site) pairs for one Python file. Raises SyntaxError."""
    tree = ast.parse(source, filename=file)
    visitor = _Visitor(file)
    visitor.visit(tree)
    return visitor.sites

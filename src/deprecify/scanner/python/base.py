"""Layer 1: the scope stack, name lookup and recording of call sites."""

from __future__ import annotations

import ast

from deprecify.known_apis import KnownApi
from deprecify.models import CallSite
from deprecify.scanner.python.bindings import Binding, Scope


class Base(ast.NodeVisitor):
    def __init__(self, file: str) -> None:
        self.file = file
        self.scopes: list[Scope] = [Scope("module")]
        self.sites: list[tuple[KnownApi, CallSite]] = []
        self._deferred: list[tuple[ast.FunctionDef | ast.AsyncFunctionDef, list[Scope]]] = []
        self._inner: set[int] = set()  # attributes that are part of a callee or a longer path

    # ── entry point ──────────────────────────────────────────────────────────

    def run(self, tree: ast.Module) -> list[tuple[KnownApi, CallSite]]:
        self.visit(tree)
        while self._deferred:  # function bodies, in the order they were defined
            func, stack = self._deferred.pop(0)
            self.scopes = stack
            for stmt in func.body:
                self.visit(stmt)
        return sorted(self.sites, key=lambda pair: pair[1].line)

    # ── recording ────────────────────────────────────────────────────────────

    @property
    def _scope(self) -> Scope:
        return self.scopes[-1]

    def _add(self, api: KnownApi, line: int, symbol: str, kind: str) -> None:
        last = symbol.rsplit(".", 1)[-1].removesuffix("()")
        if kind != "http" and last.startswith("__") and last.endswith("__"):
            return  # error.__cause__, obj.__class__: Python itself, not the SDK
        self.sites.append((api, CallSite(self.file, line, symbol, kind)))

    # ── name lookup ──────────────────────────────────────────────────────────

    def _lookup(self, name: str) -> Binding:
        for depth, scope in enumerate(reversed(self.scopes)):
            if scope.kind == "class" and depth != 0:
                continue  # class bodies are not visible from inside their methods
            if name in scope.names:
                return scope.names[name]
        return None

    def _self_attrs(self, name: str) -> dict[str, Binding] | None:
        """The class attribute table if `name` is the current method's `self`."""
        for scope in reversed(self.scopes):
            if scope.kind == "function" and scope.self_name == name and scope.owner is not None:
                return scope.owner.attrs
        return None

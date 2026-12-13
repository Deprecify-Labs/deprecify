"""Layer 6: statements that bind names: =, :=, with, for and except."""

from __future__ import annotations

import ast

from deprecify.scanner.python.bindings import Binding, Sdk
from deprecify.scanner.python.definitions import Definitions


class Statements(Definitions):
    def visit_Assign(self, node: ast.Assign) -> None:
        self.visit(node.value)
        binding = self._value_binding(node.value)
        for target in node.targets:
            self._assign(target, binding, node.value)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        self.visit(node.annotation)
        binding: Binding = None
        if node.value is not None:
            self.visit(node.value)
            binding = self._value_binding(node.value)
        if not isinstance(binding, Sdk):
            binding = self._annotation_binding(node.annotation) or binding
        if node.value is None and binding is None:
            return  # a bare declaration doesn't hide anything
        self._assign(node.target, binding, node.value)

    def visit_NamedExpr(self, node: ast.NamedExpr) -> None:
        self.visit(node.value)
        self._assign(node.target, self._value_binding(node.value), node.value)

    def visit_With(self, node: ast.With | ast.AsyncWith) -> None:
        for item in node.items:
            self.visit(item.context_expr)
            if item.optional_vars is not None:
                binding = self._value_binding(item.context_expr)
                self._assign(item.optional_vars, binding, item.context_expr)
        for stmt in node.body:
            self.visit(stmt)

    visit_AsyncWith = visit_With

    def visit_For(self, node: ast.For | ast.AsyncFor) -> None:
        self.visit(node.iter)
        self._assign(node.target, None)
        for stmt in node.body + node.orelse:
            self.visit(stmt)

    visit_AsyncFor = visit_For

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        handled = node.type.elts if isinstance(node.type, ast.Tuple) else [node.type]
        for expr in handled:
            resolved = self._resolve(expr) if expr is not None else None
            if resolved:  # except stripe.error.CardError
                self._add(resolved.api, expr.lineno, resolved.symbol, "reference")
        if node.name:
            self._scope.names[node.name] = None
        for stmt in node.body:
            self.visit(stmt)

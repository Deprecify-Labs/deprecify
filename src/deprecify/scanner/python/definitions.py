"""Layer 5: functions and classes, including `self.x = Client()` attributes."""

from __future__ import annotations

import ast

from deprecify.scanner.python.bindings import Scope, Sdk
from deprecify.scanner.python.imports import Importer
from deprecify.scanner.python.syntax import all_params, self_param


class Definitions(Importer):
    def visit_FunctionDef(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        for expr in node.decorator_list + node.args.defaults:
            self.visit(expr)
        for expr in node.args.kw_defaults:
            if expr is not None:
                self.visit(expr)
        for param in all_params(node.args):  # def f(x: genai.types.Part) -> openai.X
            if param.annotation is not None:
                self.visit(param.annotation)
        if node.returns is not None:
            self.visit(node.returns)
        owner = self._scope if self._scope.kind == "class" else None
        self_name = self_param(node) if owner is not None else None
        scope = Scope("function", self_name=self_name, owner=owner)
        for param in all_params(node.args):
            if param.arg != self_name:  # annotations are read where the function is defined
                scope.names[param.arg] = self._annotation_binding(param.annotation)
        self._scope.names[node.name] = None
        self._deferred.append((node, [*self.scopes, scope]))

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        for expr in node.decorator_list + node.bases + [k.value for k in node.keywords]:
            self.visit(expr)
        scope = Scope("class")
        self.scopes.append(scope)
        self._collect_class_attrs(node, scope)
        for stmt in node.body:
            self.visit(stmt)
        self.scopes.pop()
        self._scope.names[node.name] = None

    def _collect_class_attrs(self, node: ast.ClassDef, scope: Scope) -> None:
        """Find `self.x = Client()` in every method before reading any of them."""
        for stmt in node.body:
            if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                binding = self._annotation_binding(stmt.annotation)  # dataclass-style fields
                if binding:
                    scope.attrs[stmt.target.id] = binding
            if not isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            self_name = self_param(stmt)
            if self_name is None:
                continue
            method = Scope("function", self_name=self_name, owner=scope)
            self.scopes.append(method)
            for inner in ast.walk(stmt):
                if isinstance(inner, (ast.Import, ast.ImportFrom)):
                    self._bind_import(inner, method, record=False)
            for inner in ast.walk(stmt):
                if isinstance(inner, ast.Assign):
                    targets, value, annotation = inner.targets, inner.value, None
                elif isinstance(inner, ast.AnnAssign):
                    targets, value, annotation = [inner.target], inner.value, inner.annotation
                else:
                    continue
                for target in targets:
                    if (
                        isinstance(target, ast.Attribute)
                        and isinstance(target.value, ast.Name)
                        and target.value.id == self_name
                    ):
                        binding = self._value_binding(value)
                        if not isinstance(binding, Sdk):
                            binding = self._annotation_binding(annotation) or binding
                        if binding is not None:
                            scope.attrs.setdefault(target.attr, binding)
            self.scopes.pop()

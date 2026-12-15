"""Which names hold an API response, per function and for the module."""

from __future__ import annotations

import libcst as cst


def root_of(node: cst.CSTNode) -> cst.CSTNode:
    while True:
        if isinstance(node, cst.Subscript | cst.Attribute):
            node = node.value
        elif isinstance(node, cst.Call):
            node = node.func
        elif isinstance(node, cst.Await):
            node = node.expression
        else:
            return node


class Tracker(cst.CSTVisitor):
    """Which names hold a response, per function (and for the module)."""

    def __init__(self, clients: set[str]) -> None:
        self.clients, self.stack = clients, [None]
        self.values: dict = {}  # scope -> name -> [value expressions]
        self.tracked: dict = {}

    def visit_FunctionDef(self, node: cst.FunctionDef) -> None:
        self.stack.append(node)
        for param in node.params.params:
            self._add(param.name.value, None)

    def leave_FunctionDef(self, node: cst.FunctionDef) -> None:
        self.stack.pop()

    def _add(self, name: str, value) -> None:
        self.values.setdefault(self.stack[-1], {}).setdefault(name, []).append(value)

    def visit_Assign(self, node: cst.Assign) -> None:
        for target in node.targets:
            if isinstance(target.target, cst.Name):
                self._add(target.target.value, node.value)

    def visit_For(self, node: cst.For) -> None:
        if isinstance(node.target, cst.Name):
            self._add(node.target.value, node.iter)

    def visit_CompFor(self, node: cst.CompFor) -> None:
        if isinstance(node.target, cst.Name):
            self._add(node.target.value, node.iter)

    def leave_Module(self, node: cst.Module) -> None:
        for scope, assigned in self.values.items():
            tracked: set[str] = set()
            while True:
                more = {n for n, values in assigned.items() if self._holds_all(values, tracked)}
                if more <= tracked:
                    break
                tracked |= more
            self.tracked[scope] = tracked

    def _holds_all(self, values: list, tracked: set[str]) -> bool:
        """Every value is a response, or None: `result = None`, then `result = response`."""
        real = [v for v in values if not (isinstance(v, cst.Name) and v.value == "None")]
        return bool(real) and all(self.holds(v, tracked) for v in real)

    def holds(self, value, tracked: set[str]) -> bool:
        root = root_of(value) if value is not None else None
        if isinstance(root, cst.Name):
            api = root.value in self.clients and isinstance(value, cst.Call | cst.Await)
            return api or root.value in tracked  # part of a response, an alias, or a loop
        return False

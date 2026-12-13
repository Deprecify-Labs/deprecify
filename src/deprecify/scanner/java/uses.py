"""Layer 10: field references, method references and instanceof. The full visitor."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.scanner.java.bindings import instance
from deprecify.scanner.java.calls import Calls
from deprecify.scanner.java.syntax import named, node_text


class Visitor(Calls):
    def _visit_field_access(self, node: Node) -> None:
        resolved = self._resolve(node)
        obj = node.child_by_field_name("object")
        if (
            resolved is not None
            and "()" not in resolved.symbol
            and obj is not None
            and obj.type not in ("this", "super")
            and not self._chained(node)
        ):
            self._add(resolved.api, node, resolved.symbol, "reference")  # ChatModel.GPT_4O
        if resolved is None or "()" in resolved.symbol:
            self.visit(obj)

    def _visit_method_reference(self, node: Node) -> None:
        children = named(node)
        if len(children) >= 2:
            target = self._type(children[0]) or self._resolve(children[0])
            if target is not None and "()" not in target.symbol:  # Charge::retrieve
                self._add(
                    target.api, node, f"{target.symbol}.{node_text(children[-1])}", "reference"
                )
        for child in children[:1]:
            self.visit(child)

    def _visit_binary_expression(self, node: Node) -> None:
        rights: list[Node] = []
        while node.type == "binary_expression":  # a loop, not recursion: chains can be long
            left, right = node.child_by_field_name("left"), node.child_by_field_name("right")
            if left is None or right is None:
                break
            rights.append(right)
            node = left
        self.visit(node)
        for right in reversed(rights):
            self.visit(right)

    def _visit_instanceof_expression(self, node: Node) -> None:
        resolved = self._type(node.child_by_field_name("right"))
        if resolved is not None:
            self._add(resolved.api, node, resolved.symbol, "reference")
        name = node.child_by_field_name("name")  # if (e instanceof S3Exception s3) { s3.x() }
        if name is not None:
            self.scopes[-1].names[node_text(name)] = instance(resolved)
        self.visit(node.child_by_field_name("left"))

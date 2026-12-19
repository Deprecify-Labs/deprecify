"""tree-sitter helpers the Java and JavaScript scanners share: they read nodes the same way."""

from __future__ import annotations

from tree_sitter import Node


def node_text(node: Node | None) -> str:
    return node.text.decode("utf-8", "replace") if node is not None and node.text else ""


def operands(node: Node) -> list[Node]:
    """`a + b + c` -> [a, b, c], walking the left-deep tree in a loop.

    Long concatenations (thousands of terms in generated code) would otherwise
    exceed Python's recursion limit.
    """
    rights = []
    while (
        node.type == "binary_expression" and node_text(node.child_by_field_name("operator")) == "+"
    ):
        left, right = node.child_by_field_name("left"), node.child_by_field_name("right")
        if left is None or right is None:
            break
        rights.append(right)
        node = left
    return [node, *reversed(rights)]

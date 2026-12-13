"""Helpers that read tree-sitter nodes without any scope."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.scanner.javascript.constants import WRAPPERS


def node_text(node: Node | None) -> str:
    return node.text.decode("utf-8", "replace") if node is not None and node.text else ""


def named(node: Node | None) -> list[Node]:
    return [c for c in node.named_children if c.type != "comment"] if node is not None else []


def unwrap(node: Node) -> Node | None:
    """The expression inside a wrapper such as `(x)`, `x!` or `x as T`."""
    children = named(node)
    if not children:
        return None
    return children[-1] if node.type == "type_assertion" else children[0]


def string_value(node: Node | None) -> str | None:
    """The value of a plain string literal."""
    if node is None or node.type != "string":
        return None
    return node_text(node)[1:-1]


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


def property_name(node: Node) -> str | None:
    """`a.b` -> "b"; `a["b"]` -> "b"; anything computed -> None."""
    if node.type == "member_expression":
        return node_text(node.child_by_field_name("property")) or None
    if node.type == "subscript_expression":
        return string_value(node.child_by_field_name("index"))
    return None


def unwrap_up(node: Node) -> tuple[Node, Node | None]:
    """Climb out of wrapper expressions: returns (outermost wrapper, its parent)."""
    parent = node.parent
    while parent is not None and (
        parent.type in WRAPPERS - {"await_expression"}
        or (parent.type == "sequence_expression" and named(parent)[-1] == node)
    ):
        node, parent = parent, parent.parent
    return node, parent

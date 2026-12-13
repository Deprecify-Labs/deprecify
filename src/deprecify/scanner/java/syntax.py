"""Helpers that read tree-sitter nodes or source text without any scope."""

from __future__ import annotations

import re

from tree_sitter import Node


def node_text(node: Node | None) -> str:
    return node.text.decode("utf-8", "replace") if node is not None and node.text else ""


def named(node: Node | None) -> list[Node]:
    if node is None:
        return []
    return [c for c in node.named_children if c.type not in ("line_comment", "block_comment")]


def operands(node: Node) -> list[Node]:
    """`a + b + c` -> [a, b, c], walking the left-deep tree in a loop (chains can be long)."""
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


def dotted_name(node: Node) -> str | None:
    """`com.stripe.Stripe` written as identifiers and field accesses -> its text."""
    if node.type == "identifier":
        return node_text(node)
    if node.type in ("field_access", "scoped_identifier"):
        obj = node.child_by_field_name("object") or node.child_by_field_name("scope")
        name = node.child_by_field_name("field") or node.child_by_field_name("name")
        head = dotted_name(obj) if obj is not None else None
        return f"{head}.{node_text(name)}" if head and name is not None else None
    return None


_PACKAGE = re.compile(r"^\s*package\s+([\w.]+)\s*;", re.MULTILINE)


_DECLARED_TYPE = re.compile(r"\b(?:class|interface|enum|record)\s+([A-Z]\w*)")


def declared_package(source: str) -> str | None:
    """The `package a.b.c;` a Java file declares, if any."""
    match = _PACKAGE.search(source)
    return match.group(1) if match else None


def declared_types(source: str) -> set[str]:
    """Class, interface, enum and record names a Java file declares (a quick text scan)."""
    return set(_DECLARED_TYPE.findall(source))

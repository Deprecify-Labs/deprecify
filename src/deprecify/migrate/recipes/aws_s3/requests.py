"""Shaping 2.x requests from 1.x's positional arguments, by edits between the arguments."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.migrate.recipes.aws_s3.plan import Plan, declared_type, free_name
from deprecify.migrate.recipes.treeedits import text


def wrap(node: Node, setters: tuple[str, ...], args: list[Node], plan: Plan) -> None:
    """`(b, k)` -> `(r -> r.bucket(b).key(k))`, by edits between the arguments, so what's
    inside them is still rewritten by the other steps."""
    lam = free_name(node)
    plan.edit(args[0].start_byte, args[0].start_byte, f"{lam} -> {lam}.{setters[0]}(")
    for before, after, setter in zip(args, args[1:], setters[1:], strict=False):
        plan.edit(before.end_byte, after.start_byte, f").{setter}(")
    plan.edit(args[len(setters) - 1].end_byte, args[len(setters) - 1].end_byte, ")")


def body(root: Node, value: Node) -> str | None:
    """RequestBody for putObject's third argument: a String or a File."""
    kind = "String" if value.type in ("string_literal", "text_block") else None
    if value.type == "binary_expression" and "string_literal" in [c.type for c in value.children]:
        kind = "String"  # "text: " + more
    if value.type == "object_creation_expression":
        kind = text(value.child_by_field_name("type"))
    kind = declared_type(root, text(value)) if value.type == "identifier" else kind
    return {"String": "fromString", "File": "fromFile"}.get(kind or "")


def rename(node: Node, new: str, plan: Plan) -> None:
    name = node.child_by_field_name("name")
    if name is not None and text(name) != new:
        plan.edit(name.start_byte, name.end_byte, new)

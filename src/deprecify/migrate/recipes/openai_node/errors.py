"""v3 threw axios errors; the new client throws OpenAI.APIError. In the `catch` around a call
this recipe changed: `error.response.status` -> `error.status`, `error.response.data.error`
-> `error.error`, and `if (error.response)` -> `if (error instanceof OpenAI.APIError)`.
Any other use of `error.response` is noted.
"""

from __future__ import annotations

from tree_sitter import Node

from deprecify.migrate.recipes.openai_node import names as n
from deprecify.migrate.recipes.treeedits import Edit, descendants, replace, text


def _part(node: Node | None, name: str) -> Node | None:
    return node.child_by_field_name(name) if node is not None else None


def param_end(use: Node) -> int:
    return _part(use, "object").end_byte


def _handler(call: Node) -> Node | None:
    """The catch clause of the innermost try whose body holds `call`."""
    node = call.parent
    while node is not None:
        body = _part(node, "body")
        if (
            node.type == "try_statement"
            and body is not None
            and body.start_byte <= call.start_byte < body.end_byte
        ):
            return _part(node, "handler")
        node = node.parent
    return None


def rewrite(call: Node, cls: str | None, edits: list[Edit], say) -> None:
    handler = _handler(call)
    param = _part(handler, "parameter")
    if param is None or param.type != "identifier":
        return
    name = text(param)
    for use in descendants(_part(handler, "body")):
        if use.type != "member_expression" or text(use).replace("?.", ".") != f"{name}.response":
            continue
        up = use.parent
        field = text(_part(up, "property")) if up.type == "member_expression" else ""
        top = up.parent if up.parent is not None and up.parent.type == "member_expression" else None
        if field == "status":  # just `.response`, so edits inside can't clash
            edits.append(Edit(param_end(use), _part(up, "property").start_byte, "."))
        elif field == "data" and top is not None and text(_part(top, "property")) == "error":
            edits.append(Edit(param_end(use), _part(top, "property").start_byte, "."))
        elif not field and cls and up.type in ("parenthesized_expression", "binary_expression"):
            edits.append(replace(use, f"{name} instanceof {cls}.APIError"))
        elif not field and cls and up.type == "unary_expression":
            edits.append(replace(use, f"({name} instanceof {cls}.APIError)"))
        else:
            say(use, n.ERROR_NOTE.format(code=text(up if field else use)))

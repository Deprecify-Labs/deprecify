"""v3 returned axios responses and threw axios errors; the new client returns the body and
throws OpenAI.APIError. For the calls this recipe changed:

`res.data.choices` -> `res.choices`, `const { data } = await ...` -> `const data = await ...`,
and `(await ...).data` -> `(await ...)`; errors are in errors.py. Anything else of axios's is
noted.
"""

from __future__ import annotations

from tree_sitter import Node

from deprecify.migrate.model import Note
from deprecify.migrate.recipes.openai_node import errors
from deprecify.migrate.recipes.openai_node import names as n
from deprecify.migrate.recipes.treeedits import Edit, descendants, line, replace, text

SCOPES = {"program", "function_declaration", "function_expression", "arrow_function",
          "method_definition", "generator_function_declaration"}  # fmt: skip
AXIOS = {"status", "headers", "statusText", "config", "request"}


def _scopes(node: Node):
    while node is not None:
        if node.type in SCOPES:
            yield node.id
        node = node.parent


def _part(node: Node, name: str) -> Node | None:
    return node.child_by_field_name(name)


def _held(call: Node, names: dict, edits: list[Edit], say) -> None:
    """Where an awaited call's response goes: a name, `{ data }`, or `(await ...).data`."""
    awaited = (
        call.parent if call.parent is not None and call.parent.type == "await_expression" else None
    )
    holder = awaited.parent if awaited is not None else None
    if holder is None:
        return
    if holder.type == "parenthesized_expression" and holder.parent is not None:
        outer = holder.parent
        if outer.type == "member_expression" and text(_part(outer, "property")) == "data":
            edits.append(Edit(holder.end_byte, outer.end_byte, ""))  # just `.data`
    elif holder.type in ("variable_declarator", "assignment_expression"):
        target = _part(holder, "name") or _part(holder, "left")
        if target is not None and target.type == "identifier":
            names.setdefault(next(_scopes(holder)), set()).add(text(target))
        elif target is not None and target.type == "object_pattern":
            props = target.named_children
            only = props[0] if len(props) == 1 else None
            if (
                only is not None
                and only.type == "shorthand_property_identifier_pattern"
                and text(only) == "data"
            ):
                edits.append(replace(target, "data"))
            elif (
                only is not None
                and only.type == "pair_pattern"
                and text(_part(only, "key")) == "data"
            ):
                edits.append(replace(target, text(_part(only, "value"))))
            else:
                say(call, n.RESPONSE_NOTE.format(code=text(target), field="a destructured field"))


def rewrite(root: Node, calls: list[Node], cls: str | None, file: str, recipe: str):
    edits: list[Edit] = []
    notes: list[Note] = []
    names: dict[int, set[str]] = {}
    said: set[tuple[int, str]] = set()

    def say(node: Node, message: str) -> None:
        if (line(node), message) not in said:
            said.add((line(node), message))
            notes.append(Note(file, line(node), recipe, message))

    for call in calls:
        _held(call, names, edits, say)
        errors.rewrite(call, cls, edits, say)
    for use in descendants(root):
        obj = _part(use, "object") if use.type == "member_expression" else None
        if obj is None or obj.type != "identifier":
            continue
        if not any(text(obj) in names.get(scope, ()) for scope in _scopes(use)):
            continue
        field = text(_part(use, "property"))
        if field == "data":
            edits.append(Edit(obj.end_byte, use.end_byte, ""))  # just `.data`
        elif field in AXIOS:
            say(use, n.RESPONSE_NOTE.format(code=text(use), field=field))
    return edits, notes

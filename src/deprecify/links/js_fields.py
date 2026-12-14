"""The fields a JavaScript or TypeScript call sends: objects written out in the call."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.links.sent import UNKNOWN, Sent
from deprecify.scanner.javascript.constants import HTTP_VERBS, WRAPPERS
from deprecify.scanner.javascript.syntax import named, node_text, property_name, unwrap

SCALARS = {"string", "template_string", "number", "true", "false", "null", "undefined"}
BODY_KEYS = {"body", "data", "json", "form"}  # fetch, axios, got and ky


def _key(pair: Node) -> str | None:
    key = pair.child_by_field_name("key")
    if key is None or key.type == "computed_property_name":
        return None
    return node_text(key)[1:-1] if key.type == "string" else node_text(key)


def walk(node: Node | None, prefix: str, sent: Sent) -> None:
    """Record the field paths an object or array literal spells out."""
    while node is not None and node.type in WRAPPERS:
        node = unwrap(node)
    if node is None:
        return
    if node.type in SCALARS:
        sent.scalars.add(prefix)
    elif node.type == "call_expression" and node_text(node.child_by_field_name("function")) in (
        "JSON.stringify",
    ):
        walk((named(node.child_by_field_name("arguments")) or [None])[0], prefix, sent)
    elif node.type == "object":
        for child in named(node):
            if child.type in ("pair", "shorthand_property_identifier", "method_definition"):
                name = _key(child) if child.type == "pair" else node_text(child)
                if child.type == "method_definition":
                    name = node_text(child.child_by_field_name("name"))
                if name is None:
                    sent.open.add(prefix)
                    continue
                path = f"{prefix}.{name}" if prefix else name
                sent.paths.add(path)
                if child.type == "pair":
                    walk(child.child_by_field_name("value"), path, sent)
                elif child.type == "shorthand_property_identifier":
                    sent.open.add(path)
            else:
                sent.open.add(prefix)  # ...spread
    elif node.type == "array":
        for item in named(node):
            if item.type == "spread_element":
                sent.open.add(f"{prefix}[]")
            else:
                walk(item, f"{prefix}[]", sent)
    else:
        sent.open.add(prefix)  # a variable or a call: what it holds isn't known here


def _calls(node: Node, row: int):
    if node.start_point[0] > row or node.end_point[0] < row:
        return
    if node.type == "call_expression" and node.start_point[0] == row:
        yield node
    for child in node.named_children:
        yield from _calls(child, row)


def js_sent(root: Node, line: int, method: str, http: bool) -> Sent:
    """What the call to `method` on `line` sends. UNKNOWN when it isn't there."""
    for call in _calls(root, line - 1):
        function = call.child_by_field_name("function")
        name = node_text(function) if function and function.type == "identifier" else None
        if (name or (property_name(function) if function else None)) == method:
            break
    else:
        return UNKNOWN
    sent, args = Sent(), named(call.child_by_field_name("arguments"))
    written = not http and any(arg.type == "object" for arg in args)
    for index, arg in enumerate(args[1:] if http else args, 1):
        if arg.type in SCALARS or (written and arg.type != "object"):
            continue  # an ID, a URL or a flag, beside the request written out
        if arg.type != "object":
            sent.open.add("")  # the request, or its options, in a variable: can't tell
        elif not http:
            walk(arg, "", sent)
        elif any(child.type == "spread_element" for child in named(arg)):
            sent.open.add("")
        else:
            keys = {_key(p): p for p in named(arg) if p.type == "pair"}
            for key in BODY_KEYS & keys.keys():
                walk(keys[key].child_by_field_name("value"), "", sent)
            if not BODY_KEYS & keys.keys() and index == 1 and method in HTTP_VERBS:
                walk(arg, "", sent)  # axios.post(url, data)
    return sent

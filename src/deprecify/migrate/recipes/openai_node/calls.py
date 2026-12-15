"""`openai.createChatCompletion(request)` -> `openai.chat.completions.create(request)`.

Only at the calls the scan resolved to the v3 client, so a `createCompletion` of some other
library is never touched. v3's positional methods (`createTranscription(file, model)`) get
one request object (`{ file, model }`).
"""

from __future__ import annotations

from tree_sitter import Node

from deprecify.migrate.model import Note
from deprecify.migrate.recipes.openai_node import names as n
from deprecify.migrate.recipes.treeedits import Edit, descendants, line, replace, text


def _flagged(sites) -> set[tuple[int, str]]:
    """(line, v3 method) for each call the scan found."""
    found = set()
    for site in sites:
        method = site.symbol.rsplit(".", 1)[-1]
        if site.kind == "call" and (method in n.METHODS or method in n.REMOVED):
            found.add((site.line, method))
    return found


def _arguments(args: Node, params: tuple[str, ...]) -> str | None:
    """Positional v3 arguments as one request object, then v3's options if passed; None
    when they can't be read one by one (a spread)."""
    values = [a for a in args.named_children if a.type != "comment"]
    if any(a.type == "spread_element" for a in values):
        return None
    pairs = []
    for name, value in zip(params, values, strict=False):
        if text(value) != "undefined":
            pairs.append(name if text(value) == name else f"{name}: {text(value)}")
    extra = [text(v) for v in values[len(params) :]]
    return "(" + ", ".join(["{ " + ", ".join(pairs) + " }", *extra]) + ")"


def _method(node: Node) -> Node | None:
    """The property node of `x.method(...)`."""
    func = node.child_by_field_name("function") if node.type == "call_expression" else None
    if func is None or func.type != "member_expression":
        return None
    return func.child_by_field_name("property")


def rewrite(root: Node, sites, file: str, recipe: str) -> tuple[list[Edit], list[Note], list[Node]]:
    """The edits, the notes, and the calls changed (their responses are unwrapped next)."""
    flagged, edits, notes, changed = _flagged(sites), [], [], []
    for node in descendants(root):
        prop = _method(node)
        method = text(prop)
        if prop is None or (line(node), method) not in flagged:
            continue
        if method in n.REMOVED:
            notes.append(
                Note(file, line(node), recipe, f"Not changed: {method}. {n.REMOVED[method]}")
            )
            continue
        path, params = n.METHODS[method]
        args = node.child_by_field_name("arguments")
        count = sum(1 for a in args.named_children if a.type != "comment") if args else 0
        if params and args is not None and count:
            request = _arguments(args, params)
            if request is None:
                message = f"Not changed: {method}'s arguments are spread, so name them by hand"
                notes.append(Note(file, line(node), recipe, message))
                continue
            edits.append(replace(args, request))
        if count > (len(params) if params else 1):
            notes.append(Note(file, line(node), recipe, n.AXIOS_NOTE))
        edits.append(replace(prop, path))
        changed.append(node)
    return edits, notes, changed

"""0.x responses were dicts as well as objects; 1.x responses are objects only.

resp["choices"][0]["message"]["content"] -> resp.choices[0].message.content, and
delta.get("content", "") -> (delta.content or ""), for names that hold a response in the
same function: assigned from an API call, or from part of one, or looped over (streams).
A name that is also assigned anything else is left alone.
"""

from __future__ import annotations

import libcst as cst

from deprecify.migrate.recipes.openai_v1 import names as n
from deprecify.migrate.recipes.openai_v1.tracking import Tracker, root_of
from deprecify.migrate.recipes.pytools import expr, identifier, string


class Responses(cst.CSTTransformer):
    def __init__(self, context) -> None:
        super().__init__()
        self.context, self.stack = context, [None]

    def visit_Module(self, node: cst.Module) -> None:
        tracker = Tracker(self.context.state.get("clients", set()))
        node.visit(tracker)
        self.tracked, self.clients = tracker.tracked, tracker.clients
        self.migrated = any(f"{c} = " in node.code for c in self.clients)  # Calls made one
        self.noted: set[int] = set()

    def visit_FunctionDef(self, node) -> None:
        self.stack.append(node)

    def leave_FunctionDef(self, original, updated):
        self.stack.pop()
        return updated

    def _response(self, node: cst.CSTNode) -> bool:
        root = root_of(node)
        tracked = self.tracked.get(self.stack[-1], set())
        return isinstance(root, cst.Name) and (
            root.value in tracked or (root.value in self.clients and root is not node)
        )

    def leave_Subscript(self, original: cst.Subscript, updated: cst.Subscript):
        index = updated.slice[0].slice if len(updated.slice) == 1 else None
        key = string(index.value) if isinstance(index, cst.Index) else None  # not a[1:2]
        if identifier(key) and self._response(original.value):
            return cst.Attribute(updated.value, cst.Name(key))
        line = self.context.line(original)
        if self.migrated and key in n.RESPONSE_KEYS and line not in self.noted:  # from elsewhere?
            self.noted.add(line)
            code = cst.Module([]).code_for_node(original)
            self.context.note_line(line, n.DICT_NOTE.format(code=code, key=key))
        return updated

    def leave_Call(self, original: cst.Call, updated: cst.Call):
        func = updated.func
        if not isinstance(func, cst.Attribute) or not self._response(original.func.value):
            return updated
        if func.attr.value in ("to_dict", "to_dict_recursive") and not updated.args:
            return updated.with_changes(func=func.with_changes(attr=cst.Name("model_dump")))
        key = string(updated.args[0].value) if func.attr.value == "get" and updated.args else None
        if not identifier(key) or len(updated.args) > 2:
            return updated
        value = cst.Attribute(func.value, cst.Name(key))
        if len(updated.args) == 1:
            return value
        default = cst.Module([]).code_for_node(updated.args[1].value)
        return expr(f"({cst.Module([]).code_for_node(value)} or {default})")

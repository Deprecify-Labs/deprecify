"""Helpers for the call rewrite: finding 0.x calls and turning their arguments into 1.x."""

from __future__ import annotations

import libcst as cst

from deprecify.migrate.recipes.openai_v1 import names as n
from deprecify.migrate.recipes.pytools import dotted

BY_ID = {"retrieve", "delete", "cancel", "list_events", "download"}
COMMA = cst.Comma(whitespace_after=cst.SimpleWhitespace(" "))
EQUAL = cst.AssignEqual(cst.SimpleWhitespace(""), cst.SimpleWhitespace(""))


def old_call(qualified: set[str]) -> tuple[str, str, bool] | None:
    """(class, method, is_async) for openai.<Class>.<method>, such as acreate."""
    for name in qualified:
        parts = name.split(".")
        if len(parts) == 3 and parts[0] == "openai" and parts[1][:1].isupper():
            cls, method = parts[1], parts[2]
            if (cls, method) in n.METHODS or cls in n.REMOVED:
                return cls, method, False
            if method.startswith("a") and (cls, method[1:]) in n.METHODS:
                return cls, method[1:], True
    return None


def free_name(name: str, taken: set[str]) -> str:
    while name in taken:
        name = "openai_" + name if not name.startswith("openai_") else name + "_"
    return name


def sets_client(statement, openai: str) -> bool:
    """A top-level `openai.api_key = ...` (or another setting the client takes)."""
    if not isinstance(statement, cst.SimpleStatementLine):
        return False
    for small in statement.body:
        for target in getattr(small, "targets", ()):
            if dotted(target.target) in {f"{openai}.{s}" for s in n.MODULE_SETTINGS}:
                return True
    return False


def arguments(args, method: str) -> tuple[list[cst.Arg], list[str]]:
    """The call's arguments in 1.x form, and the client options pulled out of them."""
    out, options, positional = [], [], list(n.POSITIONAL.get(method, ()))
    for arg in args:
        key = arg.keyword.value if arg.keyword else None
        code = cst.Module([]).code_for_node(arg.value)
        if key in n.CLIENT_OPTIONS:
            options.append(f"{n.CLIENT_OPTIONS[key]}={code}")
        elif key == "id" and method in BY_ID:  # ids go first, by position
            out.insert(
                0, arg.with_changes(keyword=None, equal=cst.MaybeSentinel.DEFAULT, comma=COMMA)
            )
        elif key in n.RENAMED_ARGS or key == "engine":
            out.append(arg.with_changes(keyword=cst.Name(n.RENAMED_ARGS.get(key, "model"))))
        elif key is None and positional and not arg.star:
            out.append(arg.with_changes(keyword=cst.Name(positional.pop(0)), equal=EQUAL))
        else:
            out.append(arg)
    for index, arg in enumerate(out[:-1]):
        if arg.comma == cst.MaybeSentinel.DEFAULT:
            out[index] = arg.with_changes(comma=COMMA)
    if out:
        out[-1] = out[-1].with_changes(comma=args[-1].comma)  # keep the call's own ending
    return out, options


def client_line(name: str, cls: str, options: list[str]) -> str:
    """`client = openai.OpenAI(...)`, one option per line when that would be long."""
    line = f"{name} = {cls}({', '.join(options)})"
    if len(line) <= 88:
        return line
    return f"{name} = {cls}(\n" + "".join(f"    {option},\n" for option in options) + ")"


def bare_patch(statement: cst.CSTNode) -> bool:
    """`instructor.patch()`: instructor 0.x patching the 0.x module API in place."""
    match statement:
        case cst.SimpleStatementLine(body=[cst.Expr(value=cst.Call(func=func, args=[]))]):
            return dotted(func) == "instructor.patch"
    return False


def instructed(module: cst.Module, made: list[str], clients: list[str], context):
    """With a bare instructor.patch(), drop it and wrap each new client instead."""
    if not any(bare_patch(s) for s in module.body):
        return module, made
    context.note_line(1, n.INSTRUCTOR_NOTE)
    module = module.with_changes(body=[s for s in module.body if not bare_patch(s)])
    return module, made + [f"{c} = instructor.from_openai({c})" for c in clients]

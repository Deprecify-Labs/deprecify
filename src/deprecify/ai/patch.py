"""Put a rewritten function back where it came from, and check the file still parses."""

from __future__ import annotations

import ast
import textwrap
from dataclasses import dataclass


@dataclass(frozen=True)
class Target:
    start: int  # first line, decorators included
    end: int  # last line
    name: str | None  # the function's name; None for a top-level statement
    indent: str


def target(text: str, line: int) -> Target | None:
    """The innermost function holding `line`, or else the top-level statement holding it."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None
    lines = text.splitlines()
    functions = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)
                 and n.lineno <= line <= (n.end_lineno or n.lineno)]  # fmt: skip
    if functions:
        node = max(functions, key=lambda n: n.lineno)
        start = min([d.lineno for d in node.decorator_list] + [node.lineno])
        name = node.name
    else:
        node = next((n for n in tree.body if n.lineno <= line <= (n.end_lineno or n.lineno)), None)
        if node is None:
            return None
        start, name = node.lineno, None
    first = lines[start - 1]
    return Target(
        start, node.end_lineno or node.lineno, name, first[: len(first) - len(first.lstrip())]
    )


def code_of(text: str, where: Target) -> str:
    return "\n".join(text.splitlines()[where.start - 1 : where.end])


def _defines(code: str, name: str) -> bool:
    try:
        body = ast.parse(code).body
    except SyntaxError:
        return False
    return any(
        isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef) and n.name == name for n in body
    )


def splice(text: str, where: Target, imports: list[str], code: str) -> str | None:
    """`text` with the target replaced by `code` and any new imports added; None when the
    result doesn't parse, or the function lost its name."""
    if where.name and not _defines(textwrap.dedent(code), where.name):
        return None
    newline = "\r\n" if "\r\n" in text else "\n"
    lines = text.splitlines(keepends=True)
    block = textwrap.indent(textwrap.dedent(code).strip("\n"), where.indent) + newline
    lines[where.start - 1 : where.end] = [block]
    present = {line.strip() for line in lines}
    missing = [line + newline for line in imports if line not in present]
    if missing:
        tree = ast.parse("".join(lines)) if _parses("".join(lines)) else None
        body = tree.body if tree else []
        tops = [n for n in body if isinstance(n, ast.Import | ast.ImportFrom)]
        docstring = (
            body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
        )
        at = max(n.end_lineno or n.lineno for n in tops) if tops else 0
        if not tops and docstring:
            at = body[0].end_lineno or 1  # after the module's docstring
        lines[at:at] = missing
    result = "".join(lines)
    return result if _parses(result) else None


def _parses(text: str) -> bool:
    try:
        ast.parse(text)
    except SyntaxError:
        return False
    return True

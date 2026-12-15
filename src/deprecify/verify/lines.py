"""Which code a change touched, function by function, so "the tests ran it" means it.

A line added at the top of a module, such as a new client, runs on import whatever the
tests do, so it only counts when nothing inside a function changed.
"""

from __future__ import annotations

import ast
import difflib

from deprecify.migrate import FileChange

MODULE = "<module>"


def changed_lines(change: FileChange) -> set[int]:
    """Lines of the new text the change added or altered, without blank lines and comments."""
    old, new = change.before.splitlines(), change.after.splitlines()
    lines: set[int] = set()
    for tag, _, _, j1, j2 in difflib.SequenceMatcher(None, old, new).get_opcodes():
        if tag in ("replace", "insert"):
            lines.update(range(j1 + 1, j2 + 1))
    return {n for n in lines if new[n - 1].strip() and not new[n - 1].strip().startswith("#")}


def _owners(text: str) -> tuple[dict[int, str], dict[int, int]]:
    """Line -> the innermost function it is in, and line -> the first line of its statement
    (coverage records a statement that spans lines under its first line)."""
    owners: dict[int, str] = {}
    starts: dict[int, int] = {}
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return owners, starts
    nodes = sorted((n for n in ast.walk(tree) if isinstance(n, ast.stmt)), key=lambda n: n.lineno)
    for node in nodes:  # inner ones come later, and win
        span = range(node.lineno, (node.end_lineno or node.lineno) + 1)
        for line in span:
            starts[line] = node.lineno
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                owners[line] = node.name
    return owners, starts


def changed_functions(change: FileChange) -> dict[str, set[int]]:
    """Function name -> the statements (by first line) the change altered in it. Top-level
    ones go under MODULE, and only when no function changed."""
    (owners, starts), found = _owners(change.after), {}
    for line in changed_lines(change):
        found.setdefault(owners.get(line, MODULE), set()).add(starts.get(line, line))
    if len(found) > 1:
        found.pop(MODULE, None)
    return found

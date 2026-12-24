"""What a prompt's `expect` may hold, checked before anything is paid for.

json, values, label, contains, excludes and tool say what a right answer is; ignore_case,
tolerance and fenced (allow JSON inside a ``` block) say how strictly to compare.
"""

from __future__ import annotations

KINDS = {"json": bool, "values": dict, "label": str, "contains": list, "excludes": list,
         "tool": (dict, type(None)), "ignore_case": bool, "tolerance": (int, float),
         "fenced": bool}  # fmt: skip
SETTINGS = {"ignore_case", "tolerance", "fenced"}


def check_expect(expect: object) -> None:
    """Raises ValueError for a misspelt or impossible check, before anything is paid for."""
    if not isinstance(expect, dict):
        raise ValueError("`expect` must be an object")
    for name, value in expect.items():
        if name not in KINDS:
            raise ValueError(f"unknown check {name!r}; known: {', '.join(sorted(KINDS))}")
        if not isinstance(value, KINDS[name]) or (name == "tolerance" and value is True):
            raise ValueError(f"`expect.{name}` has the wrong type")
    for name in ("contains", "excludes"):
        if not all(isinstance(item, str) and item for item in expect.get(name, [])):
            raise ValueError(f"`expect.{name}` must be a list of texts")
    tool = expect.get("tool")
    if tool is None:
        return
    unknown = set(tool) - {"name", "arguments"}
    if unknown or not (
        isinstance(tool.get("name"), str) and isinstance(tool.get("arguments", {}), dict)
    ):
        raise ValueError("`expect.tool` needs a `name`, and may have `arguments`")


def checked(expect: dict) -> bool:
    """Whether `expect` says what a right answer is (and not only how to compare)."""
    return any(name not in SETTINGS and value is not False for name, value in expect.items())

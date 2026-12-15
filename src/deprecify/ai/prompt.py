"""What Claude is asked, and how its answer is read: one function in, one function out."""

from __future__ import annotations

import re
import textwrap

SYSTEM = """You update Python code for an API change its provider announced. You get the \
provider's notice and one function (or one top-level statement) from a repository. Rewrite \
it so it no longer uses what the notice retires, following what the notice says replaces it.

Rules:
- Change only what the notice requires. Keep the name, parameters, return value, behaviour, \
comments and style.
- Use only APIs the notice or its replacement names. Don't invent parameters, endpoints or models.
- Reply with exactly one ```python block holding the whole rewritten function (or statement). \
If it needs new imports, put them first in that block, before the code.
- If the change can't be made safely inside this code alone, reply NO_CHANGE and one sentence \
saying why."""

_BLOCK = re.compile(r"```(?:python|py)?[ \t]*\n(.*?)```", re.DOTALL)


def ask(entry, file: str, code: str, line: int, imports: list[str]) -> str:
    """The user message for one fix."""
    notice = [f"Notice: {entry.title}", f"What replaces it: {entry.replacement or 'not stated'}",
              f"Source: {entry.source}"]  # fmt: skip
    if entry.notes:
        notice.append(f"Notes: {entry.notes}")
    if entry.removed_in:
        removed = ", ".join(f"{eco} {version}" for eco, version in entry.removed_in.items())
        notice.append(f"Removed in: {removed}")
    shown = "\n".join(imports) or "(none)"
    return (
        "\n".join(notice)
        + f"\n\nFile: {file}\nImports in this file:\n```python\n{shown}\n```\n\n"
        + f"Code to update (the scan flagged line {line} of the file):\n```python\n{code}\n```"
    )


def parse(reply: str) -> tuple[list[str], str] | str:
    """(new imports, code) from a reply, or, when there's nothing to apply, the reason."""
    found = _BLOCK.search(reply)
    marker = reply.find("NO_CHANGE")
    if found is None or -1 < marker < found.start():
        why = reply.replace("NO_CHANGE", "").strip().lstrip(":-– ").strip()
        why = why or "the model made no change"
        return why.splitlines()[0][:300]
    lines = textwrap.dedent(found.group(1)).strip("\n").splitlines()
    imports: list[str] = []
    while lines and (not lines[0].strip() or lines[0].startswith(("import ", "from "))):
        line = lines.pop(0)
        if line.strip():
            imports.append(line.strip())
    code = "\n".join(lines).strip("\n")
    return (imports, code) if code else "the reply held no code"

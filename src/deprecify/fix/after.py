"""Look at the changed copy again, so "fixed" is something that was checked."""

from __future__ import annotations

import shutil
from pathlib import Path

from deprecify import textfile
from deprecify.audit import audit
from deprecify.audit.problem import Problem
from deprecify.migrate import FileChange


def left(
    tree: Path, changes: list[FileChange], problems: list[Problem], skip: tuple[str, ...],
    work: Path,
) -> dict[str, dict]:  # fmt: skip
    """The problems that are still there with the change: id -> {"places", "fix", "by"}.
    `by`: the packages that bring it in, when it can't move before they do."""
    changed = work / "checked"
    shutil.copytree(tree, changed, symlinks=True)
    for change in changes:
        like = (tree / change.file).read_bytes()
        textfile.write(changed / change.file, change.after, like=like)
    found = {p.id: p for p in audit(changed, exclude=skip, remember=False, offline=True).found}
    shutil.rmtree(changed, ignore_errors=True)
    still = [found[p.id] for p in problems if p.id in found]
    return {
        p.id: {
            "places": [{"file": s.file, "line": s.line, "what": s.what} for s in p.places],
            "fix": p.fix,
            "by": p.details.get("Brought in by", ""),
        }
        for p in still
    }

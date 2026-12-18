"""Migrations for an assistant: a plan it can show, and changes written only when asked."""

from __future__ import annotations

from pathlib import Path

from deprecify.migrate import RECIPES, WriteError, apply, migrate
from deprecify.output.migrate_text import unified


def _notes(report) -> list[str]:
    return [f"{n.file}:{n.line}: {n.message} [{n.recipe}]" for n in report.notes]


def recipes() -> list[dict]:
    return [{"id": r.id, "title": r.title, "fixes": list(r.entries)} for r in RECIPES]


def plan(path: str = ".", recipe: list[str] | None = None) -> dict:
    """What the recipes would change, as unified diffs. Nothing is written."""
    report = migrate(Path(path), recipe or ())
    return {
        "root": report.root,
        "changes": [
            {"file": c.file, "recipes": c.recipes, "diff": unified(c)} for c in report.changes
        ],  # fmt: skip
        "to_check_by_hand": _notes(report),
    }


def run(path: str = ".", recipe: list[str] | None = None, verify: bool = False, sandbox=None):
    """Write the recipes' changes. With `verify`, the project's tests run before and after
    (in `sandbox`), and only changes that broke no test are written."""
    report = migrate(Path(path), recipe or ())
    labels, broken = [], {}
    if verify:
        from deprecify.verify import verify as check

        result = check(report, sandbox)
        report, broken = result.kept, {r: sorted(t) for r, t in result.broken.items()}
        labels = [{"file": x.file, "label": x.label, "reason": x.reason} for x in result.labels]
        if result.error:
            labels.append({"file": "", "label": "needs review", "reason": result.error})
    try:
        apply(report)
    except WriteError as exc:
        return {"written": [], "error": str(exc)}
    return {"written": report.written, "skipped": report.skipped, "labels": labels,
            "left_out_for_breaking_tests": broken,
            "to_check_by_hand": _notes(report)}  # fmt: skip

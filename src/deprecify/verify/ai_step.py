"""AI fixes, checked like recipes: each on top of the recipe changes already kept, and
applied only when no test that passed before fails and the tests ran the fixed code."""

from __future__ import annotations

from collections.abc import Callable

from deprecify.migrate import FileChange, MigrationReport
from deprecify.verify.model import BROKEN, REVIEW, VERIFIED, Label, Verification, label
from deprecify.verify.model import newly_failed as broke


def merge(report: MigrationReport, fixes: list[FileChange]) -> MigrationReport:
    """`report` with each fix's text in place of its file's."""
    changes = {
        c.file: FileChange(c.file, c.before, c.after, list(c.recipes)) for c in report.changes
    }
    for fix in fixes:
        if fix.file in changes:
            changes[fix.file].after = fix.after
            changes[fix.file].recipes += fix.recipes
        else:
            changes[fix.file] = FileChange(fix.file, fix.before, fix.after, list(fix.recipes))
    recipes = report.recipes + [r for fix in fixes for r in fix.recipes]
    return MigrationReport(report.root, recipes, list(changes.values()), list(report.notes))


def check(result: Verification, fixes: list[FileChange], test: Callable) -> None:
    """Test each fix; keep those the tests pass and ran; record a label for every one."""
    kept, last = [], None
    for index, fix in enumerate(fixes):
        base = next((c.after for c in result.kept.changes if c.file == fix.file), fix.before)
        run = test(f"ai-{index}", merge(result.kept, [fix]),
                   f"Testing the AI fix for {fix.recipes[0][3:]} in {fix.file}")  # fmt: skip
        failed = broke(result.before, run)
        if failed:
            shown = ", ".join(sorted(failed)[:3])
            result.ai.append(
                Label(fix.file, fix.recipes, BROKEN, f"made {shown} fail: not applied")
            )
            continue
        found = label(FileChange(fix.file, base, fix.after, fix.recipes), run)
        if found.label != VERIFIED:
            result.ai.append(Label(fix.file, fix.recipes, REVIEW, f"{found.reason}: not applied"))
            continue
        kept.append(fix)
        last = run
        result.ai.append(
            Label(fix.file, fix.recipes, VERIFIED, "passing tests ran it, and nothing newly fails")
        )
    if len(kept) > 1:
        last = test("ai-all", merge(result.kept, kept), "Testing the AI fixes together")
        if broke(result.before, last):
            for item in result.ai:
                if item.label == VERIFIED:
                    item.label, item.reason = (
                        BROKEN,
                        "the AI fixes broke tests together: not applied",
                    )
            kept, last = [], None
    if kept:
        result.kept, result.after = merge(result.kept, kept), last

"""What verification reports: a label for every change, and why."""

from __future__ import annotations

from dataclasses import dataclass, field

from deprecify.migrate import FileChange, MigrationReport
from deprecify.verify.lines import changed_functions
from deprecify.verify.runner import Run

VERIFIED = "verified"  # nothing newly fails, and passing tests ran every changed function
REVIEW = "needs review"  # nothing failed, but no test ran the change (or there are no tests)
BROKEN = "breaks tests"  # tests that passed before fail with it: it isn't applied


@dataclass
class Label:
    file: str
    recipes: list[str]
    label: str
    reason: str


@dataclass
class Verification:
    sandbox: str
    kept: MigrationReport  # the changes to apply: those that broke no test
    labels: list[Label] = field(default_factory=list)
    before: Run | None = None
    after: Run | None = None  # with the changes kept
    migrated: Run | None = None  # with every change, when some had to be left out
    broken: dict[str, set[str]] = field(default_factory=dict)  # recipe -> tests it broke
    error: str | None = None  # why the tests couldn't be run at all
    ai: list[Label] = field(default_factory=list)  # every AI fix proposed, applied or not
    ai_notes: list[str] = field(default_factory=list)  # AI fixes not proposed, and why


def label(change: FileChange, run: Run) -> Label:
    if not change.file.endswith(".py"):
        if "passed" in run.outcomes.values():
            return Label(change.file, change.recipes, VERIFIED, "nothing newly fails with it")
        return Label(change.file, change.recipes, REVIEW, "no test passes, so nothing checks it")
    executed = run.executed.get(change.file, set())
    functions = changed_functions(change)
    missed = sorted(name for name, lines in functions.items() if not lines & executed)
    if functions and not missed:
        return Label(change.file, change.recipes, VERIFIED, "passing tests ran every change")
    if len(missed) == len(functions):
        reason = "nothing newly fails, but no passing test ran this change"
    else:
        reason = f"nothing newly fails, but no passing test ran the change in {', '.join(missed)}"
    return Label(change.file, change.recipes, REVIEW, reason)


def newly_failed(before: Run, after: Run) -> set[str]:
    """Tests that passed (or were skipped) before and fail after. Tests that already failed
    don't count against the change, and nor do tests that only exist after it."""
    if after.error:
        return {"(the tests no longer run)"}
    return {t for t in after.failed() if before.outcomes.get(t) in ("passed", "skipped")}

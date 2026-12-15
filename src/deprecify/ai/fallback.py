"""AI fixes for what no recipe covers: one function at a time, priced before it is sent.

The fixes are only proposals. `deprecify migrate --verify --allow-llm` keeps one only when
the project's tests pass with it and ran it; anything else is reported, never applied.
Model retirements are left out: which model to move to is the user's choice.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from deprecify.ai import patch, prompt
from deprecify.ai.budget import Budget
from deprecify.ai.model import most
from deprecify.migrate import RECIPES, FileChange, MigrationReport

KINDS = ("call", "reference", "http")


def candidates(check_report) -> list[tuple[object, object]]:
    """(entry, site) for findings no recipe fixes, one per Python file, in file order."""
    seen: dict[str, tuple[object, object]] = {}
    for finding in check_report.findings:
        entry = finding.deprecation
        if entry.models or any(recipe.matches(entry) for recipe in RECIPES):
            continue
        for site in finding.sites:
            if site.file.endswith(".py") and site.kind in KINDS:
                best = seen.get(site.file)
                if best is None or site.line < best[1].line:
                    seen[site.file] = (entry, site)
    return [seen[file] for file in sorted(seen)]


def proposer(root: Path, check_report, model, budget: Budget, *, max_fixes: int = 5,
             say: Callable[[str], None] = lambda text: None):  # fmt: skip
    """A function that, given the recipe changes kept so far, proposes AI fixes on top of
    them: (changes, notes)."""

    def propose(kept: MigrationReport) -> tuple[list[FileChange], list[str]]:
        texts = {change.file: change.after for change in kept.changes}
        changes, notes = [], []
        for entry, site in candidates(check_report)[:max_fixes]:
            original = (root / site.file).read_text(encoding="utf-8")
            text = texts.get(site.file, original)
            where = patch.target(text, site.line)
            if where is None:
                notes.append(
                    f"{site.file}:{site.line}: no AI fix, the code around it can't be read"
                )
                continue
            imports = [
                line.strip() for line in text.splitlines() if line.startswith(("import ", "from "))
            ]
            ask = prompt.ask(entry, site.file, patch.code_of(text, where), site.line, imports)
            label = f"{site.file}:{where.name or where.start}"
            try:
                upper = most(model.count(prompt.SYSTEM, ask))
                refused = budget.refuses(upper)
                if refused:
                    notes.append(f"{label}: no AI fix for {entry.id}, because {refused}")
                    continue
                say(f"Asking {model.name} to fix {entry.id} in {label} (up to ${upper:.2f})")
                reply = model.complete(prompt.SYSTEM, ask)
            except Exception as exc:  # the API or the key: say so and stop asking
                notes.append(f"the AI request failed, so no more were sent: {exc}")
                break
            budget.charge(reply.cost)
            parsed = (
                "the model declined this request" if reply.refused else prompt.parse(reply.text)
            )
            if isinstance(parsed, str):
                notes.append(f"{label}: no AI fix for {entry.id}: {parsed}")
                continue
            new = patch.splice(text, where, *parsed)
            if new is None:
                notes.append(
                    f"{label}: the AI fix for {entry.id} didn't fit the file, so it was dropped"
                )
                continue
            changes.append(FileChange(site.file, original, new, [f"ai:{entry.id}"]))
        return changes, notes

    return propose

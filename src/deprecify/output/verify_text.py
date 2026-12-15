"""The verification part of `deprecify migrate --verify`, as text and as JSON."""

from __future__ import annotations

from collections import Counter

from deprecify.output.labels import plural
from deprecify.verify import BROKEN, REVIEW, VERIFIED, Verification

MARK = {VERIFIED: "✔", REVIEW: "?", BROKEN: "✖"}


def _counts(run) -> str:
    if run is None:
        return "not run"
    if run.error:
        return run.error.splitlines()[0]
    counts = Counter(run.outcomes.values())
    return ", ".join(f"{n} {name}" for name, n in sorted(counts.items())) or "no tests collected"


def render(result: Verification) -> list[str]:
    lines = ["", f"VERIFICATION, in {result.sandbox}"]
    if result.before is not None:
        lines += [f"  before: {_counts(result.before)}",
                  f"  after:  {_counts(result.migrated or result.after)}"]  # fmt: skip
        if result.migrated is not None and result.kept.changes:
            lines.append(f"  without the recipes that broke tests: {_counts(result.after)}")
    if result.error:
        lines.append(f"  {result.error}")
    for item in result.labels:
        lines.append(f"  {MARK[item.label]} {item.label:<12} {item.file}: {item.reason}")
    if result.ai or result.ai_notes:
        lines.append("  AI fixes (applied only when the tests pass and ran them):")
    for item in result.ai:
        lines.append(
            f"  {MARK[item.label]} {item.label:<12} {item.file} ({item.recipes[-1]}): {item.reason}"
        )
    lines += [f"    · {note}" for note in result.ai_notes]
    for recipe, tests in sorted(result.broken.items()):
        shown = ", ".join(sorted(tests)[:3]) + (
            f" and {len(tests) - 3} more" if len(tests) > 3 else ""
        )
        lines.append(f"  {MARK[BROKEN]} {BROKEN:<12} {recipe} made {shown} fail: not applied")
    return lines


def summary(result: Verification) -> str:
    counts = Counter(item.label for item in result.labels)
    plural_label = {VERIFIED: "verified", REVIEW: "need review"}
    parts = [
        f"{plural(counts[name], 'change')} {name if counts[name] == 1 else plural_label[name]}"
        for name in (VERIFIED, REVIEW)
        if counts[name]
    ]
    if result.broken:
        parts.append(f"{plural(len(result.broken), 'recipe')} left out for breaking tests")
    applied = sum(1 for item in result.ai if item.label == VERIFIED)
    if result.ai:
        parts.append(f"{applied} of {plural(len(result.ai), 'AI fix')} applied")
    return "; ".join(parts) + "." if parts else "Nothing to verify."


def to_dict(result: Verification) -> dict:
    def run(item):
        return None if item is None else {"outcomes": item.outcomes, "error": item.error}

    return {
        "sandbox": result.sandbox,
        "error": result.error,
        "before": run(result.before),
        "after": run(result.migrated or result.after),
        "kept": run(result.after) if result.migrated else None,
        "broken": {recipe: sorted(tests) for recipe, tests in result.broken.items()},
        "labels": [item.__dict__ for item in result.labels],
        "ai": [item.__dict__ for item in result.ai],
        "ai_notes": result.ai_notes,
    }

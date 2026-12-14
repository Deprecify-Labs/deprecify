"""`deprecify diff` as plain text and as a Markdown changelog."""

from __future__ import annotations

from datetime import date
from itertools import groupby

from deprecify.openapi import BREAKING, DEPRECATION, SAFE, Change, DiffReport
from deprecify.output.labels import plural

TITLES = {BREAKING: "Breaking changes", DEPRECATION: "Deprecations", SAFE: "Other changes"}


def _sunset(change: Change, today: date) -> str:
    if change.sunset is None:
        return ""
    days = (change.sunset - today).days
    left = f"in {days} days" if days > 0 else ("today" if days == 0 else f"{-days} days ago")
    return f" Removal date: {change.sunset.day} {change.sunset:%b %Y} ({left})."


def summary(report: DiffReport) -> str:
    counts = [plural(len(report.of(BREAKING)), "breaking change"),
              plural(len(report.of(DEPRECATION)), "deprecation"),
              plural(len(report.of(SAFE)), "other change")]  # fmt: skip
    return ", ".join(counts) + "."


def _versions(report: DiffReport) -> str:
    if report.old_version or report.new_version:
        return f"version {report.old_version or '?'} → {report.new_version or '?'}"
    return "two versions"


def render(
    report: DiffReport, show_safe: int = 10, today: date | None = None, extra: list[str] = ()
) -> str:
    today = today or date.today()
    lines = [f"Compared {_versions(report)}", f"  old: {report.old}", f"  new: {report.new}"]
    for level in (BREAKING, DEPRECATION, SAFE):
        changes = report.of(level)
        if not changes:
            continue
        lines += ["", f"{TITLES[level].upper()} ({len(changes)})"]
        shown = changes if level != SAFE else changes[:show_safe]
        for operation, group in groupby(shown, key=lambda c: c.operation):
            lines.append(f"  {operation or 'Whole API'}")
            lines += [f"    {c.where}: {c.message}{_sunset(c, today)}" for c in group]
        if len(shown) < len(changes):
            lines.append(f"  … and {len(changes) - len(shown)} more (use --all to show)")
    lines += [*extra, "", summary(report)]
    return "\n".join(lines) + "\n"


def render_markdown(report: DiffReport, today: date | None = None, extra: list[str] = ()) -> str:
    today = today or date.today()
    lines = [f"## API changes: {_versions(report)}", "", summary(report)]
    for level in (BREAKING, DEPRECATION, SAFE):
        changes = report.of(level)
        if not changes:
            continue
        lines += ["", f"### {TITLES[level]} ({len(changes)})", ""]
        if level == SAFE:
            lines += ["<details><summary>Show them</summary>", ""]
        for operation, group in groupby(changes, key=lambda c: c.operation):
            lines.append(f"- **{operation or 'Whole API'}**")
            lines += [f"  - `{c.where}`: {c.message}{_sunset(c, today)}" for c in group]
        if level == SAFE:
            lines += ["", "</details>"]
    return "\n".join([*lines, *extra]) + "\n"

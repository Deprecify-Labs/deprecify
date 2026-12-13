"""Short labels shared by every output format."""

from __future__ import annotations

from deprecify.deprecations import Deprecation, when
from deprecify.deprecations.deadlines import DAYS_30, DAYS_90, LATER, NO_DATE, OVERDUE
from deprecify.known_apis import MAVEN, NPM, PYPI
from deprecify.models import Dependency

LANGUAGE = {PYPI: "Python", NPM: "JS/TS", MAVEN: "Java"}
KIND = {
    "shutdown": "shutdown",
    "removal": "removed",
    "end-of-support": "end of support",
    "deprecation": "deprecated",
}
ICON = {OVERDUE: "✖", DAYS_30: "▲", DAYS_90: "△", LATER: "○", NO_DATE: "·"}
EMOJI = {OVERDUE: "🔴", DAYS_30: "🟠", DAYS_90: "🟡", LATER: "🔵", NO_DATE: "⚪"}


def plural(count: int, word: str) -> str:
    return f"{count} {word}{'' if count == 1 else 's'}"


def requirement(dep: Dependency) -> str:
    """How each ecosystem writes a requirement: openai>=1.0, openai@^4.0, g:a:1.0."""
    if not dep.specifier:
        return dep.name
    if dep.ecosystem == NPM:
        return f"{dep.name}@{dep.specifier}"
    if dep.ecosystem == MAVEN:
        return f"{dep.name}:{dep.specifier}"
    return f"{dep.name}{dep.specifier}"


def deadline(entry: Deprecation, as_of) -> str:
    """ "shutdown 26 Aug 2026 (109 days ago)" or "deprecated, no date set"."""
    if entry.sunset is None:
        return f"{KIND[entry.kind]}, no date set"
    return f"{KIND[entry.kind]} {when(entry, as_of)}"


def files_line(files: int, languages: dict[str, int]) -> str:
    text = plural(files, "file")
    if languages:
        text += " (" + ", ".join(f"{n} {lang}" for lang, n in sorted(languages.items())) + ")"
    return text


__all__ = ["EMOJI", "ICON", "KIND", "LANGUAGE", "deadline", "files_line", "plural", "requirement"]

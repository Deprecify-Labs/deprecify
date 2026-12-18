"""What a migration reports."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Note:
    """Something a recipe found but didn't change, for a person to look at."""

    file: str
    line: int
    recipe: str
    message: str


@dataclass
class FileChange:
    file: str  # relative to the root
    before: str
    after: str
    recipes: list[str] = field(default_factory=list)


@dataclass
class MigrationReport:
    root: str
    recipes: list[str]  # the recipes that ran
    changes: list[FileChange] = field(default_factory=list)
    notes: list[Note] = field(default_factory=list)
    written: list[str] = field(default_factory=list)  # files `apply()` wrote
    skipped: list[str] = field(default_factory=list)  # changed on disk: so nothing written
    unread: list[str] = field(default_factory=list)  # files the scan couldn't read, and why

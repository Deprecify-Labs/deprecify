"""What `deprecify diff` reports: one `Change` per difference that matters to clients."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

BREAKING = "breaking"  # existing client code can fail
DEPRECATION = "deprecation"  # still works, but is marked for removal
SAFE = "safe"  # additions and relaxations: existing clients keep working
LEVELS = (BREAKING, DEPRECATION, SAFE)


@dataclass(frozen=True)
class Change:
    level: str  # one of LEVELS
    rule: str  # what kind of change, e.g. "operation-removed"
    operation: str  # "POST /v1/evals", or "" for the whole API
    where: str  # "request body: tools[].type", "parameter query.limit", ...
    message: str  # the change in plain words
    sunset: date | None = None  # a removal date the spec gives, for deprecations


@dataclass
class DiffReport:
    old: str  # where each spec came from
    new: str
    old_version: str  # each spec's info.version
    new_version: str
    changes: list[Change] = field(default_factory=list)

    def of(self, level: str) -> list[Change]:
        return [change for change in self.changes if change.level == level]

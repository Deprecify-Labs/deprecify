"""`audit()`: everything Deprecify can say about a repository, as one list of problems."""

from __future__ import annotations

import os
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path

from deprecify import advisories, settings
from deprecify.advisories import SecurityList
from deprecify.audit import repo, saved, security, shutdowns
from deprecify.audit.choices import Choices, Ignore, read
from deprecify.audit.problem import KINDS, SECURITY, SEVERITIES, SHUTDOWN, Problem
from deprecify.deprecations import CheckReport, KnowledgeBase, check, load
from deprecify.packages import Inventory
from deprecify.packages import read as read_packages
from deprecify.packages.imports import ImportFinder
from deprecify.packages.used import Usage
from deprecify.scanner.files import walk


@dataclass
class Audit:
    check: CheckReport
    repo: dict  # its name, branch, commit and address
    choices: Choices  # what deprecify.toml says
    scanned: datetime
    found: list[Problem] = field(default_factory=list)  # everything, the most urgent first
    problems: list[Problem] = field(default_factory=list)  # without what the project ignores
    ignored: list[tuple[Problem, Ignore]] = field(default_factory=list)
    days: list[dict] = field(default_factory=list)  # saved scans, one a day
    checked: tuple[str, ...] = (SHUTDOWN,)  # the kinds this audit looked for
    packages: Inventory = field(default_factory=Inventory)
    security: SecurityList = field(default_factory=SecurityList)

    def settle(self, choices: Choices, remember: bool) -> None:
        """Set apart what `choices` ignores, and save the day. Called again when somebody
        ignores a problem, so the page changes at once, without another scan."""
        self.choices, day = choices, self.check.as_of
        self.problems, self.ignored = choices.split(self.found, day)
        root = Path(self.check.scan.root)
        self.days = (
            saved.remember(root, self.problems, day, self.checked) if remember else saved.load(root)
        )


def security_list(offline: bool) -> SecurityList:
    """The daily list, unless this computer's settings turn the download off."""
    if settings.load().security_list:
        return advisories.get(offline=offline)
    kept = advisories.get(offline=True)
    kept.note = "The daily security list is turned off in Settings."
    return kept


def urgency(problem: Problem) -> tuple:
    """The most serious first, the app's own code before its tests, the earliest date first."""
    return (
        SEVERITIES.index(problem.severity),
        problem.part != "code",
        problem.due or "9999",
        KINDS.index(problem.kind),
        problem.id,
    )


def audit(
    root: str | os.PathLike[str],
    *,
    as_of: date | None = None,
    exclude: Iterable[str] = (),
    extra: Iterable[str | Path] = (),
    knowledge_base: KnowledgeBase | None = None,
    remember: bool = True,
    offline: bool = False,
) -> Audit:
    """Scan `root`. What deprecify.toml skips is skipped, and what it ignores is set apart.
    With `remember`, the result is saved on this computer for History. `offline` downloads
    nothing: the security list from before is used, when there is one."""
    base = Path(root).resolve()
    choices = read(base)
    known = knowledge_base if knowledge_base is not None else load(extra)
    skip = (*exclude, *choices.skip)
    imports = ImportFinder()
    report = check(base, as_of=as_of, exclude=skip, knowledge_base=known, on_source=imports)
    packages, listed = read_packages(base, walk(base, skip)[1]), security_list(offline)
    found = shutdowns.problems(report, known)
    if listed.made:
        found += security.problems(base, packages, listed, Usage(imports), report)
    result = Audit(report, repo.describe(base), choices, datetime.now(UTC))
    result.found, result.packages, result.security = sorted(found, key=urgency), packages, listed
    result.checked = (SHUTDOWN, SECURITY) if listed.made else (SHUTDOWN,)
    result.settle(choices, remember)
    return result

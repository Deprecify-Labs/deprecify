"""`deprecify check`: scan a repository and match it against the knowledge base."""

from __future__ import annotations

import os
from collections.abc import Iterable
from datetime import date
from pathlib import Path

from deprecify.deprecations.configs import scan_configs
from deprecify.deprecations.literals import LiteralFinder
from deprecify.deprecations.loader import load
from deprecify.deprecations.match import find
from deprecify.deprecations.model import CheckReport, KnowledgeBase
from deprecify.scanner import scan


def check(
    root: str | os.PathLike[str],
    *,
    as_of: date | None = None,
    extra: Iterable[str | Path] = (),
    exclude: Iterable[str] = (),
    knowledge_base: KnowledgeBase | None = None,
) -> CheckReport:
    """Which deprecations affect the code under `root`, judged on `as_of` (default: today).

    `extra` adds knowledge-base files or folders to the ones shipped with Deprecify.
    """
    kb = knowledge_base if knowledge_base is not None else load(extra)
    literals = LiteralFinder(kb.models)
    skip = tuple(exclude)
    report = scan(root, exclude=skip, on_source=literals)
    scan_configs(Path(report.root), skip, literals)  # model IDs in .env, YAML, JSON...
    day = as_of or date.today()
    return CheckReport(report, day, len(kb.entries), find(report, kb, literals.sites, day))

"""`deprecify audit`: everything the dashboard finds, in the terminal."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path
from typing import Annotated

import typer

from deprecify.audit import SEVERITIES
from deprecify.audit import audit as run_audit
from deprecify.cli.common import Exclude, KbPaths, Output, ShowAll, emit, fail
from deprecify.deprecations import KnowledgeBaseError
from deprecify.output import audit_json, audit_sarif, audit_text


class Shape(StrEnum):
    text = "text"
    json = "json"
    sarif = "sarif"


RENDER = {Shape.json: audit_json.render, Shape.sarif: audit_sarif.render}
FormatOption = typer.Option("--format", "-f", help="Output format: text, json or sarif.")
Offline = typer.Option(
    "--offline", help="Download nothing. The security list from before is used, if there is one."
)
FailOn = typer.Option(
    "--fail-on",
    help="Exit with code 1 when a problem is this serious or worse: critical, high, medium or low.",
)


def audit(
    path: Annotated[Path, typer.Argument(help="Repository to check.")] = Path("."),
    output_format: Annotated[Shape, FormatOption] = Shape.text,
    as_json: Annotated[bool, typer.Option("--json", help="Same as --format json.")] = False,
    output: Output = None,
    fail_on: Annotated[str | None, FailOn] = None,
    offline: Annotated[bool, Offline] = False,
    kb: KbPaths = None,
    show_all: ShowAll = False,
    exclude: Exclude = None,
) -> None:
    """Check everything: a health score, shutdowns, security problems, and what fixes each."""
    if fail_on is not None and fail_on not in SEVERITIES:
        fail(f"--fail-on must be one of {', '.join(SEVERITIES)}")
    try:
        found = run_audit(path, exclude=exclude or (), extra=kb or (), offline=offline)
    except (NotADirectoryError, KnowledgeBaseError) as exc:
        fail(str(exc))
    shape = Shape.json if as_json else output_format
    if shape in RENDER:
        emit(RENDER[shape](found), output)
    else:
        emit(audit_text.render(found, show_places=10**9 if show_all else 5), output)
    if fail_on is not None:
        worst = min((SEVERITIES.index(p.severity) for p in found.problems), default=len(SEVERITIES))
        if worst <= SEVERITIES.index(fail_on):
            raise typer.Exit(code=1)

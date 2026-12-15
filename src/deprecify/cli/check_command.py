"""`deprecify check`: which deprecations affect a repository, and how soon."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Annotated

import typer

from deprecify.cli.common import (
    Ecosystems,
    Exclude,
    Format,
    KbPaths,
    KitPaths,
    Output,
    Providers,
    ShowAll,
    ecosystems,
    emit,
    fail,
    fmt,
    keep,
)
from deprecify.deprecations import FAIL_ON, KnowledgeBaseError, bucket
from deprecify.deprecations import check as run_check
from deprecify.kit.load import knowledge_base, load_kit
from deprecify.output import check_html, check_json, check_markdown, check_text, sarif

RENDER = {
    Format.json: check_json.render,
    Format.sarif: sarif.render,
    Format.html: check_html.render,
}
FailOn = typer.Option(
    "--fail-on",
    help="Exit with code 1 when anything is overdue, due within 90 days (soon), or any.",
)
AsOf = typer.Option("--as-of", help="Judge deadlines on this date (YYYY-MM-DD).")


def check(
    path: Annotated[Path, typer.Argument(help="Repository to check.")] = Path("."),
    output_format: Annotated[Format, fmt("text, json, markdown, sarif or html")] = Format.text,
    as_json: Annotated[bool, typer.Option("--json", help="Same as --format json.")] = False,
    output: Output = None,
    fail_on: Annotated[str | None, FailOn] = None,
    as_of: Annotated[str | None, AsOf] = None,
    kb: KbPaths = None,
    kit: KitPaths = None,
    show_all: ShowAll = False,
    ecosystem: Ecosystems = None,
    provider: Providers = None,
    exclude: Exclude = None,
) -> None:
    """Find the deprecated APIs, retired models and unsupported SDKs your code uses."""
    if fail_on is not None and fail_on not in FAIL_ON:
        fail(f"--fail-on must be one of {', '.join(FAIL_ON)}")
    try:
        day = date.fromisoformat(as_of) if as_of else None
    except ValueError:
        fail(f"--as-of needs a date like 2027-01-31, not {as_of!r}")
    wanted = ecosystems(ecosystem)
    try:
        known = knowledge_base([load_kit(k) for k in kit], kb or ()) if kit else None
        report = run_check(
            path, as_of=day, extra=kb or (), exclude=exclude or (), knowledge_base=known
        )
    except (NotADirectoryError, KnowledgeBaseError) as exc:
        fail(str(exc))
    report.findings = [
        f for f in report.findings if keep(f.ecosystems, f.deprecation.provider, wanted, provider)
    ]
    chosen = Format.json if as_json else output_format
    if chosen in RENDER:
        emit(RENDER[chosen](report), output)
    elif chosen == Format.markdown:
        emit(check_markdown.render(report, show_sites=10**9 if show_all else 20), output)
    else:
        emit(check_text.render(report, show_sites=10**9 if show_all else 5), output)
    if fail_on is not None:
        buckets = {bucket(f.deprecation, report.as_of) for f in report.findings}
        if buckets & FAIL_ON[fail_on]:
            raise typer.Exit(code=1)

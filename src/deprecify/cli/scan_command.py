"""`deprecify scan`: which API SDKs a repository uses, and where."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from deprecify.cli.common import (
    Ecosystems,
    Exclude,
    Format,
    Output,
    Providers,
    ShowAll,
    ecosystems,
    emit,
    fail,
    fmt,
    keep,
)
from deprecify.output import scan_html, scan_text
from deprecify.scanner import scan as run_scan


def scan(
    path: Annotated[Path, typer.Argument(help="Repository to scan.")] = Path("."),
    output_format: Annotated[Format, fmt("text, json, markdown or html")] = Format.text,
    as_json: Annotated[bool, typer.Option("--json", help="Same as --format json.")] = False,
    output: Output = None,
    show_all: ShowAll = False,
    ecosystem: Ecosystems = None,
    provider: Providers = None,
    exclude: Exclude = None,
) -> None:
    """Find which API SDKs a Python, JavaScript/TypeScript or Java repository uses, and where."""
    chosen = Format.json if as_json else output_format
    if chosen == Format.sarif:
        fail("SARIF is for `deprecify check`, which reports problems; scan only lists APIs")
    wanted = ecosystems(ecosystem)
    try:
        report = run_scan(path, exclude=exclude or ())
    except NotADirectoryError as exc:
        fail(str(exc))
    report.apis = [u for u in report.apis if keep(u.ecosystem, u.provider, wanted, provider)]
    if chosen == Format.json:
        emit(json.dumps(report.to_dict(), indent=2) + "\n", output)
    elif chosen == Format.markdown:
        emit(scan_text.render_markdown(report), output)
    elif chosen == Format.html:
        emit(scan_html.render(report), output)
    else:
        emit(scan_text.render(report, show_sites=10**9 if show_all else 5), output)
    if report.errors and chosen == Format.text and output is None:
        typer.echo(f"\n{len(report.errors)} file(s) could not be read:", err=True)
        for error in report.errors:
            typer.echo(f"    {error}", err=True)

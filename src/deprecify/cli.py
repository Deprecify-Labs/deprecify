"""Command-line interface: `deprecify scan .`"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from deprecify import __version__
from deprecify.models import ScanReport
from deprecify.scanner import scan as run_scan

app = typer.Typer(
    help="Find the APIs your code calls and the breaking changes coming for them.",
    no_args_is_help=True,
    add_completion=False,
)


def _version(value: bool) -> None:
    if value:
        typer.echo(f"deprecify {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool | None,
        typer.Option("--version", callback=_version, is_eager=True, help="Show version and exit."),
    ] = None,
) -> None:
    """Deprecify: deprecate your API without breaking your customers."""


def _print_report(report: ScanReport, show_sites: int) -> None:
    typer.echo(f"Scanned {report.files_scanned} Python files in {report.root}\n")
    if not report.apis:
        typer.echo("No known API SDKs found.")
    for usage in report.apis:
        declared = (
            f"{usage.declared.name}{usage.declared.specifier} ({usage.declared.source})"
            if usage.declared
            else "not declared in a manifest"
        )
        typer.echo(f"● {usage.provider}  [{declared}]  {len(usage.call_sites)} uses")
        for site in usage.call_sites[:show_sites]:
            typer.echo(f"    {site.file}:{site.line}  {site.symbol}")
        hidden = len(usage.call_sites) - show_sites
        if hidden > 0:
            typer.echo(f"    … and {hidden} more (use --all to show)")
    if report.errors:
        typer.echo(f"\n{len(report.errors)} file(s) could not be read:", err=True)
        for error in report.errors:
            typer.echo(f"    {error}", err=True)


@app.command()
def scan(
    path: Annotated[Path, typer.Argument(help="Repository to scan.")] = Path("."),
    as_json: Annotated[bool, typer.Option("--json", help="Print a JSON report.")] = False,
    show_all: Annotated[bool, typer.Option("--all", help="Show every call site.")] = False,
) -> None:
    """Find which API SDKs a Python repository uses, and where."""
    try:
        report = run_scan(path)
    except NotADirectoryError as exc:
        typer.echo(f"error: {exc}", err=True)
        raise typer.Exit(code=2) from exc

    if as_json:
        typer.echo(json.dumps(report.to_dict(), indent=2))
    else:
        _print_report(report, show_sites=10**9 if show_all else 5)


if __name__ == "__main__":
    app()

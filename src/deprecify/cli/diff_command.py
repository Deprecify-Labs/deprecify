"""`deprecify diff`: what changed between two versions of an OpenAPI spec, for clients."""

from __future__ import annotations

from typing import Annotated

import typer

from deprecify.cli.common import Format, Output, ShowAll, emit, fail, fmt
from deprecify.openapi import BREAKING, DEPRECATION, SpecError
from deprecify.openapi import diff as run_diff
from deprecify.output import diff_json, diff_text

Spec = typer.Argument(help="A spec file (JSON or YAML) or an https:// URL.")
FailOn = typer.Option(
    "--fail-on", help="Exit with code 1 on breaking changes (breaking), or on deprecations too."
)
LEVELS_FOR = {"breaking": {BREAKING}, "deprecation": {BREAKING, DEPRECATION}}


def diff(
    old: Annotated[str, Spec],
    new: Annotated[str, Spec],
    output_format: Annotated[Format, fmt("text, json or markdown")] = Format.text,
    as_json: Annotated[bool, typer.Option("--json", help="Same as --format json.")] = False,
    output: Output = None,
    show_all: ShowAll = False,
    fail_on: Annotated[str | None, FailOn] = None,
) -> None:
    """Compare two OpenAPI 3 specs: breaking changes, deprecations and other changes."""
    if fail_on is not None and fail_on not in LEVELS_FOR:
        fail("--fail-on must be breaking or deprecation")
    output_format = Format.json if as_json else output_format
    if output_format in (Format.sarif, Format.html):
        fail("diff supports --format text, json or markdown")
    try:
        report = run_diff(old, new)
    except SpecError as exc:
        fail(str(exc))
    if output_format == Format.json:
        emit(diff_json.render(report), output)
    elif output_format == Format.markdown:
        emit(diff_text.render_markdown(report), output)
    else:
        emit(diff_text.render(report, show_safe=10**9 if show_all else 10), output)
    if fail_on and any(change.level in LEVELS_FOR[fail_on] for change in report.changes):
        raise typer.Exit(code=1)

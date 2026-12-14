"""`deprecify diff`: what changed between two versions of an OpenAPI spec, for clients."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from deprecify.cli.common import Exclude, Format, Output, ShowAll, emit, fail, fmt
from deprecify.known_apis import PROVIDER_INFO
from deprecify.links import link
from deprecify.openapi import BREAKING, DEPRECATION, SpecError, diff_documents, load_spec
from deprecify.output import diff_code, diff_json, diff_text
from deprecify.scanner import scan

Spec = typer.Argument(help="A spec file (JSON or YAML) or an https:// URL.")
FailOn = typer.Option(
    "--fail-on",
    help="Exit with code 1 on breaking changes (breaking), or on deprecations too. "
    "With --code, only changes that reach your code count.",
)
Code = typer.Option("--code", help="Also show the places in this repository each change reaches.")
Provider = typer.Option(
    "--provider", "-p", help="Whose API the spec describes, e.g. openai. Found from its servers."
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
    code: Annotated[Path | None, Code] = None,
    provider: Annotated[str | None, Provider] = None,
    exclude: Exclude = None,
) -> None:
    """Compare two OpenAPI 3 specs: breaking changes, deprecations and other changes."""
    if fail_on is not None and fail_on not in LEVELS_FOR:
        fail("--fail-on must be breaking or deprecation")
    if provider is not None and provider not in PROVIDER_INFO:
        fail(f"unknown provider {provider!r}: `deprecify apis` lists them")
    output_format = Format.json if as_json else output_format
    if output_format in (Format.sarif, Format.html):
        fail("diff supports --format text, json or markdown")
    try:
        old_doc, new_doc = load_spec(old), load_spec(new)
    except SpecError as exc:
        fail(str(exc))
    report = diff_documents(old_doc, new_doc, old, new)
    reached = None
    if code is not None:
        try:
            scanned = scan(code, exclude=exclude or ())
        except NotADirectoryError as exc:
            fail(str(exc))
        reached = link(report, old_doc, new_doc, scanned, provider)
    if output_format == Format.json:
        emit(diff_json.render(report, reached and diff_code.to_dict(reached)), output)
    elif output_format == Format.markdown:
        extra = diff_code.render_markdown(reached) if reached else []
        emit(diff_text.render_markdown(report, extra=extra), output)
    else:
        extra = diff_code.render(reached) if reached else []
        emit(diff_text.render(report, 10**9 if show_all else 10, extra=extra), output)
    counted = [r.change for r in reached.reaches] if reached else report.changes
    if fail_on and any(change.level in LEVELS_FOR[fail_on] for change in counted):
        raise typer.Exit(code=1)

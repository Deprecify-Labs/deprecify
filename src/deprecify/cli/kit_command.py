"""`deprecify kit`: make a provider's migration kit, and the workflow their customers run."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from deprecify.cli.common import Output, emit, fail

app = typer.Typer(
    help="Migration kits: a provider's deprecations and fixes, for their customers' Deprecify.",
    no_args_is_help=True,
)


@app.command()
def init(
    old: Annotated[str, typer.Argument(help="The spec before: a file or an https URL.")],
    new: Annotated[str, typer.Argument(help="The spec after.")],
    provider: Annotated[
        str, typer.Option("--provider", "-p", help="Its name in `deprecify apis`.")
    ],
    source: Annotated[str, typer.Option("--source", help="The announcement's https:// link.")],
    output: Output = None,
) -> None:
    """Draft a kit from two versions of your OpenAPI spec, to check and complete."""
    from deprecify.kit.draft import draft
    from deprecify.openapi import SpecError, load_spec

    if not source.startswith("https://"):
        fail("--source must be an https:// link to the announcement")
    try:
        text = draft(load_spec(old), load_spec(new), provider, source)
    except SpecError as exc:
        fail(str(exc))
    emit(text, output)


@app.command()
def action(
    kit: Annotated[str, typer.Argument(help="Where the kit is published: an https:// URL.")],
    provider: Annotated[str, typer.Option("--provider", "-p", help="Your API's name.")] = "the API",
    output: Output = None,
) -> None:
    """The workflow your customers copy in: it opens pull requests that apply your kit."""
    from deprecify.kit.workflow import workflow

    if not kit.startswith("https://"):
        fail("publish the kit at an https:// URL, so customers' workflows can fetch it")
    emit(workflow(provider, kit), output)


@app.command(name="check")
def check_kit(kit: Annotated[Path, typer.Argument(help="The kit to check.")]) -> None:
    """Check that a kit loads: its entries, provider and renames."""
    from deprecify.deprecations import KnowledgeBaseError
    from deprecify.kit.load import knowledge_base, load_kit

    try:
        loaded = load_kit(kit)
        knowledge_base([loaded])
    except KnowledgeBaseError as exc:
        fail(str(exc))
    counts = f"{len(loaded.entries)} deprecations and {len(loaded.renames)} renames"
    typer.echo(f"{kit}: {counts}, for {loaded.provider}")

"""`deprecify migrate`: fix what `check` finds, with tested recipes. A dry run by default."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from deprecify.cli.common import Exclude, Format, Output, emit, fail, fmt
from deprecify.deprecations import KnowledgeBaseError
from deprecify.migrate import RECIPES, apply, migrate
from deprecify.output import migrate_text

Apply = typer.Option("--apply", help="Write the changes. Without it, show them as a diff.")
Recipes = typer.Option("--recipe", "-r", help="Run only this recipe (see --list). Repeatable.")
ListRecipes = typer.Option("--list", help="List the recipes and what they fix.")


def migrate_(
    path: Annotated[Path, typer.Argument(help="Repository to migrate.")] = Path("."),
    write: Annotated[bool, Apply] = False,
    recipe: Annotated[list[str] | None, Recipes] = None,
    show: Annotated[bool, ListRecipes] = False,
    output_format: Annotated[Format, fmt("text or json")] = Format.text,
    as_json: Annotated[bool, typer.Option("--json", help="Same as --format json.")] = False,
    output: Output = None,
    exclude: Exclude = None,
) -> None:
    """Fix deprecated API calls and retired model IDs with tested recipes."""
    if show:
        for item in RECIPES:
            typer.echo(f"{item.id}\n    {item.title}")
            if item.entries:
                typer.echo(f"    fixes: {', '.join(item.entries)}")
        return
    chosen = Format.json if as_json else output_format
    if chosen not in (Format.text, Format.json):
        fail("migrate supports --format text or json")
    try:
        report = migrate(path, recipe or (), exclude=exclude or ())
    except (NotADirectoryError, KnowledgeBaseError, ValueError) as exc:
        fail(str(exc))
    if write:
        apply(report)
    if chosen == Format.json:
        emit(migrate_text.render_json(report), output)
    else:
        emit(migrate_text.render(report, applied=write), output)

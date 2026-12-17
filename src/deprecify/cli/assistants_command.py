"""`deprecify mcp` (the MCP server) and `deprecify assistants` (setting it up)."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from deprecify.assistants.setup import CLIENTS, instructions
from deprecify.assistants.setup_files import write as write_files
from deprecify.cli.common import fail
from deprecify.extras import missing


def mcp() -> None:
    """Run the MCP server over stdio, for Claude Code, Codex, Cursor and Antigravity."""
    try:
        from deprecify.assistants.server import build
    except ImportError as exc:
        fail(missing("the MCP server", "mcp", exc))
    build().run("stdio")


def assistants(
    client: Annotated[
        list[str] | None, typer.Argument(help=f"Any of: {', '.join(CLIENTS)}.")
    ] = None,
    write: Annotated[
        bool,
        typer.Option("--write", help="Add the MCP server and the rule to this project's files."),
    ] = False,
    path: Annotated[Path, typer.Option("--path", help="The project to set up.")] = Path("."),
) -> None:
    """Show how to add Deprecify to an AI coding assistant, or set it up with --write."""
    chosen = client or list(CLIENTS)
    unknown = [c for c in chosen if c not in CLIENTS]
    if unknown:
        fail(f"unknown assistant {unknown[0]!r}: choose from {', '.join(CLIENTS)}")
    for name in chosen:
        if not write:
            typer.echo(instructions(name))
            continue
        written, problems = write_files(name, path)
        for problem in problems:
            typer.echo(f"{name}: {problem}", err=True)
        if written:
            typer.echo(f"{name}: wrote {', '.join(written)}")
        elif not problems:
            typer.echo(f"{name}: already set up")

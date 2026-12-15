"""`deprecify key`: keep an Anthropic API key in this machine's keychain, for AI fixes.

You don't need one if you've signed in with `ant auth login`, or set ANTHROPIC_API_KEY:
the Anthropic SDK finds those itself. The key is never printed, never written to a file
by Deprecify, and only ever sent to Anthropic's API.
"""

from __future__ import annotations

import typer

from deprecify.ai import keys
from deprecify.cli.common import fail

app = typer.Typer(help="Keep an Anthropic API key in this machine's keychain, for AI fixes.",
                  no_args_is_help=True)  # fmt: skip


@app.command("set")
def set_key() -> None:
    """Save a key. Signing in with `ant auth login` works too, with no key to keep."""
    key = typer.prompt("Anthropic API key", hide_input=True).strip()
    if not key or any(ch.isspace() for ch in key) or len(key) > 300:
        fail("that doesn't look like an API key")
    try:
        keys.store(key)
    except Exception as exc:  # no keyring, or no usable keychain
        fail(str(exc))
    typer.echo("Saved in this machine's keychain.")


@app.command()
def status() -> None:
    """Say where AI fixes will get their key from, without showing it."""
    typer.echo(f"AI fixes will use {keys.source()}.")


@app.command()
def forget() -> None:
    """Remove the saved key."""
    typer.echo("Removed the saved key." if keys.forget() else "No key was saved.")

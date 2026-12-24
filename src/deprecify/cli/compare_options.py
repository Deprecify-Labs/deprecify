"""The options `deprecify compare` takes."""

from __future__ import annotations

import json
import os
from pathlib import Path

import typer

from deprecify.cli.common import fail

Prompts = typer.Argument(help="The prompts to compare on: one JSON object per line (.jsonl).")
Old = typer.Option("--from", help="The model your app uses now, such as gpt-4o.")
New = typer.Option("--to", help="The model to try. Default: the one its provider names.")
Runs = typer.Option("--runs", min=1, max=10, help="Times each prompt runs on each model.")
Margin = typer.Option("--margin", min=1, max=50,
                      help="Points the pass rate may drop and still be safe.")  # fmt: skip
MaxCost = typer.Option("--max-cost", min=0, help="Dollars this run may cost. It never goes past.")
MaxTokens = typer.Option("--max-tokens", min=1, max=200_000,
                         help="Longest answer, where the prompt sets no limit itself.")  # fmt: skip
PriceOption = typer.Option("--price", help="MODEL=IN,OUT: dollars per million tokens. Repeatable.")
OldSet = typer.Option("--old-set", help="NAME=VALUE: a setting for the old model. Repeatable.")
NewSet = typer.Option("--new-set", help="NAME=VALUE: a setting for the new model, such as "
                      "reasoning_effort=none; NAME= leaves one out. Repeatable.")  # fmt: skip
BaseUrl = typer.Option("--base-url", help="A server that speaks OpenAI's Chat Completions API, "
                       "such as http://localhost:11434/v1. Default: OpenAI.")  # fmt: skip
KeyEnv = typer.Option("--key-env", help="The environment variable that holds the key. Default: "
                      "OPENAI_API_KEY, and none for another --base-url.")  # fmt: skip
Answers = typer.Option("--answers", help="Folder of saved answers. It keeps itself out of Git.")
Record = typer.Option("--record", help="Only save the old model's answers, before it retires.")
Estimate = typer.Option("--estimate", help="Show the most this can cost, and stop.")
Yes = typer.Option("--yes", "-y", help="Don't ask before paid calls.")
AllowUnsure = typer.Option("--allow-unsure", help='Exit with 0 on "not enough data" too.')
Example = typer.Option("--example", help="Try it on made-up models and answers: no key, no cost.")

ANSWERS = Path(".deprecify") / "answers"


def settings(values: list[str] | None, option: str) -> dict:
    """NAME=VALUE pairs; numbers, true and false are read as such, and an empty value removes."""
    found = {}
    for value in values or ():
        name, equals, text = value.partition("=")
        if not name or not equals or name in ("model", "messages", "stream", "n"):
            fail(f"{option} {value}: write it as NAME=VALUE, such as temperature=0")
        try:
            found[name] = json.loads(text) if text else None
        except ValueError:
            found[name] = text
    return found


def key(name: str | None, official: bool) -> str | None:
    """The key, only ever from the environment, and OpenAI's only ever for OpenAI."""
    if name is None and not official:
        return None
    return os.environ.get(name or "OPENAI_API_KEY", "").strip() or None


NO_KEY = """there is no key in {name}, and {calls} calls are still to be made.
Type yours without it showing, in this terminal:
  read -rs {name} && export {name}
Or try it with no key and no cost: deprecify compare --example"""

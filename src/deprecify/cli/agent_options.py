"""The options `deprecify agent-check` takes."""

from __future__ import annotations

from enum import StrEnum

import typer

from deprecify.cli.ai_options import MonthlyCap

__all__ = ["MonthlyCap"]


class AgentName(StrEnum):
    claude = "claude"
    recorded = "recorded"


DocsOption = typer.Option("--docs", help="A folder of the API's docs (Markdown, text, HTML).")
TasksOption = typer.Option("--tasks", help="A TOML file of tasks. Default: one per operation.")
LimitOption = typer.Option("--limit", help="How many tasks to derive from the spec.")
AgentOption = typer.Option("--agent", help="recorded (replays --recorded) or claude (your key).")
RecordedOption = typer.Option("--recorded", help="Saved attempts to replay, for --agent recorded.")
RecordOption = typer.Option("--record", help="Save the attempts to this file, to replay later.")
AttemptsOption = typer.Option("--attempts", min=1, max=20, help="Attempts per task.")
MaxCost = typer.Option("--max-cost", help="Dollars --agent claude may cost in this run.")
TimeoutOption = typer.Option("--timeout", help="Seconds for installing, and for all programs.")

"""The options for AI fixes (`--allow-llm` and its limits), and making the proposer."""

from __future__ import annotations

import os
from pathlib import Path

import typer

from deprecify.ai import keys
from deprecify.ai.budget import MONTHLY_CAP, Budget
from deprecify.cli.common import fail
from deprecify.extras import missing

AllowLlm = typer.Option(
    "--allow-llm",
    help="Ask Claude to fix what no recipe covers, with your own key or `ant auth login`. "
    "Needs --verify: a fix is kept only when the tests pass and ran it.",
)
MaxCost = typer.Option("--max-cost", help="Dollars AI fixes may cost in this run.")
MonthlyCap = typer.Option(
    "--monthly-cap",
    help=f"Dollars AI fixes may cost in a calendar month (default ${MONTHLY_CAP:.0f}, or "
    "DEPRECIFY_MONTHLY_CAP).",
)
MaxFixes = typer.Option("--max-fixes", help="The most AI fixes to ask for, one per file.")


def proposer(path: Path, verify: bool, max_cost: float, monthly_cap: float | None,
             max_fixes: int, exclude: list[str], say):  # fmt: skip
    """The function that proposes AI fixes, after checking the options make sense."""
    if not verify:
        fail("--allow-llm needs --verify: an AI fix is only kept when the tests pass with it")
    try:
        from deprecify.ai.model import ClaudeModel

        model = ClaudeModel(key=keys.stored())
    except ImportError as exc:
        fail(missing("--allow-llm", "ai", exc))
    from deprecify.ai.fallback import proposer as make
    from deprecify.deprecations import check

    cap = (
        monthly_cap
        if monthly_cap is not None
        else float(os.environ.get("DEPRECIFY_MONTHLY_CAP", MONTHLY_CAP))
    )
    say(f"AI fixes use {keys.source()}, at most ${max_cost:.2f} this run")
    found = check(path, exclude=exclude)
    return make(Path(found.scan.root), found, model, Budget(max_cost, cap),
                max_fixes=max_fixes, say=say)  # fmt: skip

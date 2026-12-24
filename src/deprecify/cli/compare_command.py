"""`deprecify compare`: is the new model as good as the old one, on your own prompts?"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Annotated

import typer

from deprecify.cli import compare_options as o
from deprecify.cli.ai_options import MonthlyCap
from deprecify.cli.common import Format, Output, emit, fail, fmt


def compare(
    prompts: Annotated[Path | None, o.Prompts] = None,
    old: Annotated[str | None, o.Old] = None,
    new: Annotated[str | None, o.New] = None,
    runs: Annotated[int, o.Runs] = 3,
    margin: Annotated[int, o.Margin] = 5,
    max_cost: Annotated[float, o.MaxCost] = 5.0,
    monthly_cap: Annotated[float | None, MonthlyCap] = None,
    max_tokens: Annotated[int, o.MaxTokens] = 1000,
    price: Annotated[list[str] | None, o.PriceOption] = None,
    old_set: Annotated[list[str] | None, o.OldSet] = None,
    new_set: Annotated[list[str] | None, o.NewSet] = None,
    base_url: Annotated[str | None, o.BaseUrl] = None,
    key_env: Annotated[str | None, o.KeyEnv] = None,
    answers: Annotated[Path, o.Answers] = o.ANSWERS,
    record: Annotated[bool, o.Record] = False,
    estimate: Annotated[bool, o.Estimate] = False,
    yes: Annotated[bool, o.Yes] = False,
    allow_unsure: Annotated[bool, o.AllowUnsure] = False,
    example: Annotated[bool, o.Example] = False,
    output_format: Annotated[Format, fmt("text, json or html")] = Format.text,
    output: Output = None,
) -> None:
    """Send the same prompts to two models, check every answer, and say whether the change is
    safe, not safe, or can't be told yet. Experimental: its options may still change."""
    from deprecify.ai.budget import MONTHLY_CAP, Budget
    from deprecify.compare import setup
    from deprecify.compare.model import SAFE, UNSURE, CompareError
    from deprecify.output import compare_html, compare_text

    if output_format not in (Format.text, Format.json, Format.html):
        fail("compare supports --format text, json or html")
    say = lambda text: typer.echo(text, err=True)  # noqa: E731
    default = float(os.environ.get("DEPRECIFY_MONTHLY_CAP", MONTHLY_CAP))
    budget = Budget(max_cost, monthly_cap if monthly_cap is not None else default)
    try:
        if example:
            run = setup.example(Path(tempfile.mkdtemp(prefix="deprecify-example-")))
        else:
            if prompts is None or old is None:
                fail("give a prompts file and --from MODEL, or try: deprecify compare --example")
            official = base_url is None
            run = setup.real(
                prompts, old, new, runs=runs, margin=margin / 100, max_tokens=max_tokens,
                old_set=o.settings(old_set, "--old-set"), new_set=o.settings(new_set, "--new-set"),
                prices=price or [], url=base_url, key=o.key(key_env, official),
                folder=answers, budget=budget, record=record, say=say,
            )  # fmt: skip
        calls, cost = run.estimate(record)
        if estimate:
            typer.echo(f"{calls} calls to make, at most ${cost:.2f}. Nothing was sent.")
            return
        if calls and not run.free:
            if cost > max_cost:
                fail(f"{calls} calls could cost up to ${cost:.2f}, and the limit is "
                     f"${max_cost:.2f}. Raise --max-cost, or use fewer prompts, --runs or "
                     "--max-tokens")  # fmt: skip
            if run.needs_key:
                fail(o.NO_KEY.format(name=key_env or "OPENAI_API_KEY", calls=calls))
            say(f"{calls} paid calls, at most ${cost:.2f} (limit ${max_cost:.2f}).")
            if not yes and not sys.stdin.isatty():
                fail("add --yes to make paid calls without being asked")
            if not yes and not typer.confirm("Continue?", err=True):
                raise typer.Exit(code=2)
        if record:
            say(run.record())
            return
        result = run.compare()
    except CompareError as exc:
        fail(str(exc))
    if output_format == Format.json:
        emit(json.dumps(result, ensure_ascii=False, indent=2) + "\n", output)
    else:
        emit(
            (compare_html if output_format == Format.html else compare_text).render(result), output
        )
    say("See the answers side by side: deprecify ui")
    if result["verdict"] != SAFE and not (allow_unsure and result["verdict"] == UNSURE):
        raise typer.Exit(code=1)

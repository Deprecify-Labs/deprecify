"""Runs a comparison: both models on every prompt, checks, a re-run of what looks broken."""

from __future__ import annotations

from dataclasses import replace

from deprecify.compare.ask import Asker
from deprecify.compare.checks import failures
from deprecify.compare.cost import LIMITS
from deprecify.compare.expect import checked
from deprecify.compare.model import (
    BETTER,
    BROKE,
    FAILED,
    STEADY,
    UNCHECKED,
    WORSE,
    Answer,
    Gone,
    Prompt,
    Row,
    Side,
)  # fmt: skip
from deprecify.compare.plan import Plan, first_runs, rerun_cap, reruns
from deprecify.compare.verdict import AGAIN, confirmed, suspect


def side(plan: Plan, prompt: Prompt, answers: list[Answer]) -> Side:
    ours = not any(name in {**prompt.options, **plan.old_set, **plan.new_set} for name in LIMITS)
    if ours:  # cut off by --max-tokens, which the app doesn't have: that says nothing about it
        answers = [replace(a, error="reached --max-tokens") if a.finish == "length" else a
                   for a in answers]  # fmt: skip
    good = [a for a in answers if not a.error]
    return Side(good, [failures(a, prompt.expect) for a in good],
                [a.error for a in answers if a.error])  # fmt: skip


def compare(plan: Plan, prompts: list[Prompt], asker: Asker) -> list[Row]:
    url = asker.api.url
    found = asker.gather(first_runs(plan, prompts, url))
    rows = []
    for i, prompt in enumerate(prompts):
        sides = [side(plan, prompt, found[2 * i + n]) for n in (0, 1)]
        rows.append(_first(Row(prompt, *sides)))
    suspects = sorted((r for r in rows if r.state == WORSE), key=lambda r: not r.prompt.critical)
    again = suspects[: rerun_cap(len(prompts))]
    if again:
        asker.say(f"Running {len(again)} again, to see whether they really broke...")
        try:
            found = asker.gather(reruns(plan, [r.prompt for r in again], url))
        except Gone as exc:  # retired, with too few answers saved: they stay "worse"
            asker.stopped = asker.stopped or str(exc)
            return rows
        for i, row in enumerate(again):
            sides = [side(plan, row.prompt, found[2 * i + n])
                     for n in (0, 1)]  # fmt: skip
            row.again = (sides[0], sides[1])
            if all(len(s.answers) == AGAIN for s in sides):
                row.state = BROKE if confirmed(row, *sides) else STEADY
    return rows


def _first(row: Row) -> Row:
    if not row.old.answers or not row.new.answers:
        row.state = FAILED
    elif not checked(row.prompt.expect):
        row.state = UNCHECKED
    elif suspect(row):
        row.state = WORSE
    elif row.new.rate > row.old.rate:
        row.state = BETTER
    return row

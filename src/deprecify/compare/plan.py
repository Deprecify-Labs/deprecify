"""What a comparison will ask, before anything is sent: so its cost can be shown first."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from deprecify.compare.ask import Asker, Want
from deprecify.compare.cost import LIMITS
from deprecify.compare.expect import checked
from deprecify.compare.model import Prompt
from deprecify.compare.provider import OPENAI
from deprecify.compare.verdict import AGAIN


@dataclass(frozen=True)
class Plan:
    old: str
    new: str
    old_set: dict = field(default_factory=dict)  # settings to change for one model; None: leave out
    new_set: dict = field(default_factory=dict)
    runs: int = 3
    margin: float = 0.05
    max_tokens: int = 1000


def body(plan: Plan, prompt: Prompt, new: bool, url: str) -> dict:
    """The request for a prompt. The app's own length limit is kept, else --max-tokens."""
    made = {"model": plan.new if new else plan.old, "messages": prompt.messages, **prompt.options}
    if prompt.tools:
        made["tools"] = prompt.tools
    made.update(plan.new_set if new else plan.old_set)
    made = {name: value for name, value in made.items() if value is not None}
    if not any(name in made for name in LIMITS):
        made[LIMITS[0] if url == OPENAI else LIMITS[1]] = plan.max_tokens
    return made


def want(plan: Plan, prompt: Prompt, new: bool, start: int, count: int, url: str) -> Want:
    made = body(plan, prompt, new, url)
    same = new and made == body(plan, prompt, False, url)
    return Want(prompt.id, made, start, count, "second" if same else "")


def first_runs(plan: Plan, prompts: list[Prompt], url: str) -> list[Want]:
    return [want(plan, p, new, 0, plan.runs, url) for p in prompts for new in (False, True)]


def rerun_cap(prompts: int) -> int:
    """How many suspects are run again. More than this, and the pass rates say it already."""
    return max(10, math.ceil(prompts / 10))


def reruns(plan: Plan, prompts: list[Prompt], url: str) -> list[Want]:
    return [want(plan, p, new, plan.runs, AGAIN, url) for p in prompts for new in (False, True)]


def estimate(plan: Plan, prompts: list[Prompt], asker: Asker) -> tuple[int, float]:
    """The most calls and dollars this can take: every first run, and the dearest re-runs."""
    url = asker.api.url
    calls, cost = asker.most(first_runs(plan, prompts, url))
    extra = []
    for prompt in filter(lambda p: checked(p.expect), prompts):
        sides = [want(plan, prompt, new, 0, plan.runs + AGAIN, url) for new in (False, True)]
        less = asker.most(first_runs(plan, [prompt], url))
        more = asker.most(sides)
        extra.append((more[1] - less[1], more[0] - less[0]))
    for dollars, count in sorted(extra, reverse=True)[: rerun_cap(len(prompts))]:
        calls, cost = calls + count, cost + dollars
    return calls, cost


def recording(plan: Plan, prompts: list[Prompt], url: str) -> list[Want]:
    """Every answer the old model could be asked for, re-runs included, for when it's gone."""
    return [want(plan, p, False, 0, plan.runs + AGAIN, url) for p in prompts]

"""Claude as the agent: a tool loop on this machine, through the Anthropic SDK, with your own
key or `ant auth login`. It can list and read the docs it's given and submit a program, and
nothing else. Each request is priced at its most first, and not sent if that breaks a limit."""

from __future__ import annotations

import json

from deprecify.agentcheck.agents import brief
from deprecify.agentcheck.docs import Docs
from deprecify.agentcheck.model import Attempt, Task
from deprecify.agentcheck.tasks import Suite
from deprecify.ai.model import FALLBACK_BETA, MAX_TOKENS, MODEL, dollars, most

MAX_TURNS = 12
_OBJECT = {"type": "object", "additionalProperties": False}
TOOLS = [
    {"name": "list_docs", "description": "List the documentation files: the API's spec and docs.",
     "input_schema": {**_OBJECT, "properties": {}}},
    {"name": "read_doc", "description": "Read a page of one documentation file. A long file "
     "comes in pages; the end of a page says where the next one starts.",
     "input_schema": {**_OBJECT, "properties": {"name": {"type": "string"},
                                                "start": {"type": "integer", "minimum": 0}},
                      "required": ["name"]}},
    {"name": "submit", "description": "Submit the finished Python program. This ends the task.",
     "input_schema": {**_OBJECT, "properties": {"code": {"type": "string"}}, "required": ["code"]}},
]  # fmt: skip
NUDGE = "Use the tools: read what you need from the docs, then submit the program."


def _tokens(messages: list) -> int:
    """An upper estimate of the input, without a counting request: about 3 characters a token."""
    return len(json.dumps(TOOLS)) // 3 + len(json.dumps(messages, default=str)) // 3


def _check(name: str, data) -> str | None:
    """What's wrong with a tool's input; None when it's usable. Streamed inputs can be cut off."""
    if not isinstance(data, dict):
        return "the input isn't an object"
    if name == "read_doc" and (
        not isinstance(data.get("name"), str) or not isinstance(data.get("start", 0), int)
    ):
        return "read_doc needs a file name, and start as a whole number"
    if name == "submit" and not (isinstance(data.get("code"), str) and data["code"].strip()):
        return "submit needs the program as code"
    return None if name in {t["name"] for t in TOOLS} else f"there's no tool named {name}"


class Claude:
    name = f"Claude ({MODEL})"

    def __init__(self, budget, client=None, key: str | None = None) -> None:
        if client is None:
            import anthropic  # the `ai` extra

            client = anthropic.Anthropic(api_key=key) if key else anthropic.Anthropic()
        self.client, self.budget = client, budget

    def solve(self, task: Task, suite: Suite, docs: Docs) -> Attempt:
        messages: list = [{"role": "user", "content": brief(task, suite)}]
        tools = [{**tool, "eager_input_streaming": True} for tool in TOOLS]
        cost = 0.0
        for turn in range(1, MAX_TURNS + 1):
            if why := self.budget.refuses(most(_tokens(messages))):
                return Attempt(task.id, "", turn - 1, cost, f"stopped before turn {turn}: {why}")
            with self.client.beta.messages.stream(
                model=MODEL, max_tokens=MAX_TOKENS, betas=[FALLBACK_BETA], fallbacks="default",
                output_config={"effort": "high"}, tools=tools, messages=messages,
            ) as stream:  # fmt: skip
                message = stream.get_final_message()
            spent = dollars(message.model, message.usage.input_tokens, message.usage.output_tokens)
            cost += spent
            self.budget.charge(spent)
            if message.stop_reason in ("refusal", "max_tokens"):
                why = (
                    "Claude declined the task"
                    if message.stop_reason == "refusal"
                    else "the reply ran out of room"
                )
                return Attempt(task.id, "", turn, cost, why)
            messages.append(
                {"role": "assistant", "content": message.content}
            )  # as sent: thinking stays valid
            if message.stop_reason == "pause_turn":
                continue
            uses = [block for block in message.content if block.type == "tool_use"]
            results = []
            for use in uses:
                problem = _check(use.name, use.input)
                if use.name == "submit" and problem is None:
                    return Attempt(task.id, use.input["code"], turn, cost)
                if problem is None and use.name == "read_doc":
                    answer = docs.read(use.input["name"], use.input.get("start", 0))
                else:
                    answer = problem or docs.listing()
                results.append({"type": "tool_result", "tool_use_id": use.id, "content": answer,
                                **({"is_error": True} if problem else {})})  # fmt: skip
            messages.append({"role": "user", "content": results or NUDGE})
        return Attempt(task.id, "", MAX_TURNS, cost, f"no program after {MAX_TURNS} turns")

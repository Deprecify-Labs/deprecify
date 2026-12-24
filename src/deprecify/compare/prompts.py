"""Reads the prompts to compare on: one JSON object per line.

    {"id": "inv-1", "prompt": "Invoice: ...", "expect": {"json": true, "values": {"total": 9.5}}}

`messages` can take the place of `prompt`; `tools` and `options` are what the app sends with it.
"""

from __future__ import annotations

import json
from pathlib import Path

from deprecify.compare.expect import check_expect
from deprecify.compare.model import CompareError, Prompt

FIELDS = {"id", "prompt", "messages", "expect", "tools", "options", "critical"}
RESERVED = {"model", "messages", "tools", "stream", "n"}  # set by the comparison itself


def load(path: Path) -> list[Prompt]:
    try:
        lines = path.read_text(encoding="utf-8-sig").split("\n")
    except UnicodeDecodeError as exc:
        raise CompareError(f"{path} isn't UTF-8 text (byte {exc.start})") from None
    except OSError as exc:
        raise CompareError(f"can't read {path}: {exc.strerror}") from None
    prompts, seen = [], {}
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            prompt = _prompt(json.loads(line), number)
        except (ValueError, RecursionError) as exc:
            raise CompareError(f"{path}:{number}: {exc}") from None
        if prompt.id in seen:
            raise CompareError(f"{path}:{number}: the id {prompt.id!r} is also on line "
                               f"{seen[prompt.id]}")  # fmt: skip
        seen[prompt.id] = number
        prompts.append(prompt)
    if not prompts:
        raise CompareError(f"no prompts in {path}")
    return prompts


def repeated(prompts: list[Prompt]) -> int:
    """How many prompts are copies of an earlier one. Copies make a result look surer than it is."""
    texts = [json.dumps([p.messages, p.tools], sort_keys=True) for p in prompts]
    return len(texts) - len(set(texts))


def _prompt(data: object, number: int) -> Prompt:
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    if unknown := sorted(set(data) - FIELDS):
        raise ValueError(f"unknown field {unknown[0]!r}; known: {', '.join(sorted(FIELDS))}")
    if ("prompt" in data) == ("messages" in data):
        raise ValueError("give either `prompt` (text) or `messages` (a list)")
    messages = data.get("messages")
    if "prompt" in data:
        messages = [{"role": "user", "content": data["prompt"]}]
    _check_messages(messages)
    tools, options = data.get("tools", []), data.get("options", {})
    if not isinstance(tools, list) or not all(isinstance(t, dict) for t in tools):
        raise ValueError("`tools` must be a list of objects")
    if not isinstance(options, dict):
        raise ValueError("`options` must be an object")
    if taken := sorted(RESERVED & set(options)):
        raise ValueError(f"`options` can't set {taken[0]!r}")
    critical = data.get("critical", False)
    if not isinstance(critical, bool):
        raise ValueError("`critical` must be true or false")
    expect = data.get("expect", {})
    check_expect(expect)
    name = data.get("id", f"line-{number}")
    if not isinstance(name, str | int) or isinstance(name, bool) or not str(name).strip():
        raise ValueError("`id` must be text")
    return Prompt(str(name), messages, expect, tools, options, critical)


def _check_messages(messages: object) -> None:
    if not isinstance(messages, list) or not messages:
        raise ValueError("`messages` must be a list with at least one message")
    for message in messages:
        if not isinstance(message, dict) or not isinstance(message.get("role"), str):
            raise ValueError("every message needs a `role`")
        content = message.get("content")
        if content is None and message.get("tool_calls"):
            continue
        if not isinstance(content, str):
            raise ValueError("message `content` must be text: images and audio aren't covered yet")
        if len(messages) == 1 and not content.strip():
            raise ValueError("the prompt is empty")

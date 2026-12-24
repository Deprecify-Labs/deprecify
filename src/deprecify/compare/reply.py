"""Reads what a Chat Completions server sent back."""

from __future__ import annotations

import json
import urllib.error

from deprecify.compare.model import Answer


def read_error(exc: urllib.error.HTTPError) -> dict:
    try:
        error = json.loads(exc.read(100_000))["error"]
        return error if isinstance(error, dict) else {"message": error}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def read_answer(data: dict, seconds: float) -> Answer:
    try:
        choice, usage = data["choices"][0], data.get("usage") or {}
        message = choice["message"]
        calls = [c["function"] for c in message.get("tool_calls") or [] if "function" in c]
        tools = [
            {"name": str(c["name"]), "arguments": str(c.get("arguments") or "")} for c in calls
        ]
        finish = str(choice.get("finish_reason"))
        return Answer(
            text=str(message.get("content") or ""),
            tools=tools,
            finish=finish,
            tokens_in=int(usage.get("prompt_tokens") or 0),
            tokens_out=int(usage.get("completion_tokens") or 0),
            seconds=round(seconds, 3),
            model=str(data.get("model") or ""),
            refused=bool(message.get("refusal")) or finish == "content_filter",
        )
    except (KeyError, IndexError, TypeError, AttributeError):
        raise ValueError("not a Chat Completions answer") from None

"""The 1.x names a test needs: the class to patch, and the type a fake response stands for."""

from __future__ import annotations

import libcst as cst

from deprecify.migrate.recipes.openai_v1.names import METHODS, RESOURCES
from deprecify.migrate.recipes.pytools import string


def patch_target(cls: str, method: str, is_async: bool) -> str:
    """ "chat.Completions.create" for ("ChatCompletion", "create", False)."""
    path, new = RESOURCES[cls][1], METHODS[cls, method]
    if "." in new:  # audio: transcriptions.create -> audio.Transcriptions, create
        sub, new = new.split(".")
        path = f"{path}.{sub[0].upper()}{sub[1:]}"
    head, _, last = path.rpartition(".")
    last = ("Async" if is_async else "") + last
    return f"{head + '.' if head else ''}{last}.{new}"


def _keys(node) -> dict:
    if isinstance(node, cst.Dict):
        return {string(e.key): e.value for e in node.elements if isinstance(e, cst.DictElement)}
    if isinstance(node, cst.Call) and getattr(node.func, "value", None) == "dict":
        return {a.keyword.value: a.value for a in node.args if a.keyword}
    return {}


def response_type(node) -> str | None:
    """The 1.x type a fake response literal stands for, from its keys."""
    keys = _keys(node)
    first = keys.get("choices") or keys.get("data")
    items = first.elements if isinstance(first, cst.List) and first.elements else ()
    inner = _keys(items[0].value) if items else {}
    if "choices" in keys:
        if "delta" in inner:
            return "chat.ChatCompletionChunk"
        return (
            "chat.ChatCompletion"
            if "message" in inner
            else "Completion"
            if "text" in inner
            else None
        )
    return "CreateEmbeddingResponse" if "embedding" in inner else None

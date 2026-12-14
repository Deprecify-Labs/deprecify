"""Request bodies and success responses: their media types and schemas."""

from __future__ import annotations

from deprecify.openapi.rules import quoted
from deprecify.openapi.schemas import REQUEST, RESPONSE, SchemaDiff


def _content(diff_resolver, node) -> tuple[dict, dict]:
    resolved, _ = diff_resolver.resolve(node)
    resolved = resolved if isinstance(resolved, dict) else {}
    content = resolved.get("content")
    return resolved, content if isinstance(content, dict) else {}


def _where(base: str, media: str, content: dict) -> str:
    return base if len(content) == 1 else f"{base} ({media})"


def compare_request_body(diff: SchemaDiff, old_op: dict, new_op: dict) -> None:
    a, old = _content(diff.old, old_op.get("requestBody"))
    b, new = _content(diff.new, new_op.get("requestBody"))
    if b.get("required") is True and a.get("required") is not True:
        diff.add("request-body-now-required", "request body")
    gone = [media for media in old if media not in new]
    if gone and new:
        diff.add("request-media-type-removed", "request body", names=quoted(gone))
    for media in sorted(old.keys() & new.keys()):
        old_schema, new_schema = old[media].get("schema"), new[media].get("schema")
        if old_schema is not None and new_schema is not None:
            where = _where("request body", media, old)
            diff.compare(old_schema, new_schema, REQUEST, where)


def compare_responses(diff: SchemaDiff, old_op: dict, new_op: dict) -> None:
    """Only success responses: clients are built around them. New error codes don't count."""
    old, new = old_op.get("responses") or {}, new_op.get("responses") or {}
    for code in sorted(old, key=str):
        if not str(code).startswith("2"):
            continue
        if code not in new:
            diff.add("success-response-removed", f"response {code}", names=f"`{code}`")
            continue
        _, before = _content(diff.old, old[code])
        _, after = _content(diff.new, new[code])
        gone = [media for media in before if media not in after]
        if gone:
            diff.add("response-media-type-removed", f"response {code}", names=quoted(gone))
        for media in sorted(before.keys() & after.keys()):
            old_schema, new_schema = before[media].get("schema"), after[media].get("schema")
            if old_schema is not None and new_schema is not None:
                where = _where(f"response {code}", media, before)
                diff.compare(old_schema, new_schema, RESPONSE, where)

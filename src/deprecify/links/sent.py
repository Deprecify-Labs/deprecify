"""What a call sends, when its request is written out in the code, and what that means
for a change to one field."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from deprecify.openapi import Change

# Changes that hurt calls that still send the field, and changes that hurt calls that don't.
WHEN_SENT = {
    "parameter-removed", "parameter-deprecated", "request-type-narrowed", "request-enum-added",
    "request-enum-value-removed", "request-property-removed", "property-deprecated",
    "request-variant-removed",
}  # fmt: skip
WHEN_MISSING = {
    "required-parameter-added", "parameter-now-required", "required-property-added",
    "property-now-required",
}  # fmt: skip


@dataclass
class Sent:
    """Field paths such as "model", "messages" and "messages[].role". `open` holds the paths
    whose value isn't written out (a variable, **kwargs); "" means the whole request.
    `scalars` holds those written as a string or number, which have nothing inside."""

    paths: set[str] = field(default_factory=set)
    open: set[str] = field(default_factory=set)
    scalars: set[str] = field(default_factory=set)


UNKNOWN = Sent(open={""})


def field_of(change: Change) -> str | None:
    """The request field a change is about: "messages[].name" or "limit"; None for others."""
    if change.where.startswith("request body"):
        _, colon, path = change.where.partition(": ")
        return re.sub(r" \([^)]*\)", "", path) if colon else None
    if change.where.startswith("parameter query."):
        return change.where.removeprefix("parameter query.")
    return None


def _prefixes(path: str) -> list[str]:
    cuts = [m.start() for m in re.finditer(r"\.|\[\]", path)]
    return ["", *(path[:cut] for cut in cuts)]


def status(change: Change, sent: Sent) -> str | None:
    """How a change reaches one call: "sends it", "may send it", "doesn't send it",
    "may not send it" or "calls it"; None when the call can't be affected."""
    name = field_of(change)
    if name is None or change.rule not in WHEN_SENT | WHEN_MISSING:
        return "calls it"
    prefixes = _prefixes(name)
    if any(prefix in sent.scalars for prefix in prefixes[1:]):
        return None  # input="hi" can't hold the input[] item that changed
    known = name in sent.paths or (name.endswith("[]") and name[:-2] in sent.paths)
    unsure = any(prefix in sent.open for prefix in prefixes)
    if change.rule in WHEN_SENT:
        if known:
            return "may send it" if name.endswith("[]") else "sends it"
        return "may send it" if unsure else None
    if known:
        return None
    return "may not send it" if unsure else "doesn't send it"

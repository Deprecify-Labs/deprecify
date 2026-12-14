"""When a deprecated operation goes away, if the spec says.

Looked for in order: an `x-sunset`-style extension, a declared `Sunset` response
header, then a date in a sentence of the summary or description that talks about
removal ("OpenAI scheduled the shutdown of the Evals API for November 30, 2026").
"""

from __future__ import annotations

import json
import re
from datetime import date

from deprecify.dates import find_dates
from deprecify.openapi.refs import Resolver

EXTENSIONS = ("x-sunset", "x-sunset-date", "x-deprecation-date", "x-removal-date")
_REMOVAL = re.compile(
    r"shut\s?down|sunset|retire|remov|end[- ]of[- ](?:life|support)|no longer|deprecat", re.I
)
_SENTENCE = re.compile(r"(?<=[.!?])\s+|\n+")


def sunset_of(operation: dict, resolver: Resolver) -> date | None:
    for key in EXTENSIONS:
        if dates := find_dates(str(operation.get(key, ""))):
            return dates[0]
    for response in (operation.get("responses") or {}).values():
        resolved, _ = resolver.resolve(response)
        headers = resolved.get("headers") if isinstance(resolved, dict) else None
        for name, header in (headers or {}).items():
            if str(name).lower() == "sunset":
                header, _ = resolver.resolve(header)
                if dates := find_dates(json.dumps(header, default=str)):
                    return dates[0]
    text = f"{operation.get('summary') or ''}. {operation.get('description') or ''}"
    for sentence in _SENTENCE.split(text):
        if _REMOVAL.search(sentence) and (dates := find_dates(sentence)):
            return max(dates)
    return None

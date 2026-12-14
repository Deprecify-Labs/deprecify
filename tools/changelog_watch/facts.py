"""Turn a web page into the facts worth watching: dates, model IDs and API paths."""

from __future__ import annotations

import re
from html.parser import HTMLParser

from deprecify.dates import find_dates

# Lowercase IDs with a digit and a separator: gpt-4o-2024-08-06, claude-opus-4-5, gemini-2.5-pro.
_MODEL = re.compile(r"(?<![\w./-])[a-z][a-z0-9]*(?:[-.][a-z0-9]+)+(?![\w-])")
_PATH = re.compile(r"(?<![\w/])/v\d+(?:/[A-Za-z_{}][\w{}.-]*)+")
_VERSION = re.compile(r"^v?\d+(?:\.\d+)+$|^v\d")  # v12.1.0, v2: versions, not model IDs
_SKIP_TAGS = {"script", "style", "noscript", "svg", "template"}


class _Text(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        self._skip += tag in _SKIP_TAGS

    def handle_endtag(self, tag: str) -> None:
        self._skip -= tag in _SKIP_TAGS and self._skip > 0

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self.parts.append(data)


def text_of(html: str) -> str:
    parser = _Text()
    parser.feed(html)
    return " ".join(" ".join(parser.parts).split())


def facts(text: str) -> list[str]:
    """Sorted facts such as "date:2026-08-26", "id:gpt-4o" and "path:/v1/assistants"."""
    found = {f"date:{d.isoformat()}" for d in find_dates(text)}
    for token in _MODEL.findall(text):
        if any(c.isdigit() for c in token) and 4 <= len(token) <= 60 and not _VERSION.match(token):
            found.add(f"id:{token}")
    found |= {f"path:{path.rstrip('.')}" for path in _PATH.findall(text)}
    return sorted(found)

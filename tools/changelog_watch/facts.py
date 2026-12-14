"""Turn a web page into the facts worth watching: dates, model IDs and API paths."""

from __future__ import annotations

import re
from datetime import date
from html.parser import HTMLParser

MONTHS = {
    name: number
    for number, names in enumerate(
        [("jan", "january"), ("feb", "february"), ("mar", "march"), ("apr", "april"),
         ("may",), ("jun", "june"), ("jul", "july"), ("aug", "august"),
         ("sep", "sept", "september"), ("oct", "october"), ("nov", "november"),
         ("dec", "december")],
        start=1,
    )
    for name in names
}  # fmt: skip
_ORDINAL = "(?:st|nd|rd|th)?"  # 1st, 2nd, 3rd, 4th
_MONTH = "|".join(sorted(MONTHS, key=len, reverse=True))
_DATES = (
    re.compile(rf"\b(?P<m>{_MONTH})\.?\s+(?P<d>\d{{1,2}}){_ORDINAL},?\s+(?P<y>20\d\d)\b", re.I),
    re.compile(rf"\b(?P<d>\d{{1,2}}){_ORDINAL}\s+(?P<m>{_MONTH})\.?,?\s+(?P<y>20\d\d)\b", re.I),
    re.compile(r"(?<![\w-])(?P<y>20\d\d)-(?P<m>\d\d)-(?P<d>\d\d)(?![\w-])"),  # not inside an ID
)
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


def _date(match: re.Match) -> str | None:
    month = match.group("m")
    number = int(month) if month.isdigit() else MONTHS.get(month.lower().rstrip("."))
    try:
        return date(int(match.group("y")), number or 0, int(match.group("d"))).isoformat()
    except ValueError:
        return None


def facts(text: str) -> list[str]:
    """Sorted facts such as "date:2026-08-26", "id:gpt-4o" and "path:/v1/assistants"."""
    found = {f"date:{d}" for pattern in _DATES for m in pattern.finditer(text) if (d := _date(m))}
    for token in _MODEL.findall(text):
        if any(c.isdigit() for c in token) and 4 <= len(token) <= 60 and not _VERSION.match(token):
            found.add(f"id:{token}")
    found |= {f"path:{path.rstrip('.')}" for path in _PATH.findall(text)}
    return sorted(found)

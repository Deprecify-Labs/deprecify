"""Find calendar dates written in prose: "November 30, 2026", "26 Aug 2026", "2026-08-26".

Shared by `deprecify diff` (sunset dates in a spec's descriptions) and the changelog
watcher. A date inside an identifier, such as gpt-4o-2024-08-06, doesn't count.
"""

from __future__ import annotations

import re
from datetime import date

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
_PATTERNS = (
    re.compile(rf"\b(?P<m>{_MONTH})\.?\s+(?P<d>\d{{1,2}}){_ORDINAL},?\s+(?P<y>20\d\d)\b", re.I),
    re.compile(rf"\b(?P<d>\d{{1,2}}){_ORDINAL}\s+(?P<m>{_MONTH})\.?,?\s+(?P<y>20\d\d)\b", re.I),
    re.compile(r"(?<![\w-])(?P<y>20\d\d)-(?P<m>\d\d)-(?P<d>\d\d)(?![\w-])"),  # not inside an ID
)


def _date(match: re.Match) -> date | None:
    month = match.group("m")
    number = int(month) if month.isdigit() else MONTHS.get(month.lower().rstrip("."))
    try:
        return date(int(match.group("y")), number or 0, int(match.group("d")))
    except ValueError:
        return None


def find_date_spans(text: str) -> list[tuple[int, int, date]]:
    """(start, end, date) for every date written in `text`, in order."""
    return sorted(
        (m.start(), m.end(), d) for p in _PATTERNS for m in p.finditer(text) if (d := _date(m))
    )


def find_dates(text: str) -> list[date]:
    """Every date in `text`, in the order they appear, without repeats."""
    return list(dict.fromkeys(d for _, _, d in find_date_spans(text)))

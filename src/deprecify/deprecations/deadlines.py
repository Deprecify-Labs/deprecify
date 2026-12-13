"""Group findings by how soon they break."""

from __future__ import annotations

from datetime import date

from deprecify.deprecations.model import Deprecation

OVERDUE = "overdue"
DAYS_30 = "within 30 days"
DAYS_90 = "within 90 days"
LATER = "later"
NO_DATE = "no date set"
BUCKETS = (OVERDUE, DAYS_30, DAYS_90, LATER, NO_DATE)  # most urgent first

# --fail-on levels: the buckets that make `deprecify check` exit with code 1.
FAIL_ON = {
    "overdue": {OVERDUE},
    "soon": {OVERDUE, DAYS_30, DAYS_90},
    "any": set(BUCKETS),
}


def days_left(entry: Deprecation, as_of: date) -> int | None:
    """Days until the sunset date: negative once it has passed, None when there is none."""
    return (entry.sunset - as_of).days if entry.sunset is not None else None


def bucket(entry: Deprecation, as_of: date) -> str:
    days = days_left(entry, as_of)
    if days is None:
        return NO_DATE
    if days <= 0:
        return OVERDUE
    if days <= 30:
        return DAYS_30
    return DAYS_90 if days <= 90 else LATER


def when(entry: Deprecation, as_of: date) -> str:
    """Plain words for the deadline: "on 14 Jan 2027 (in 32 days)", "42 days ago"."""
    days = days_left(entry, as_of)
    if entry.sunset is None or days is None:
        return "no date set"
    day = f"{entry.sunset.day} {entry.sunset:%b %Y}"
    if days > 0:
        return f"{day} (in {days} day{'' if days == 1 else 's'})"
    if days == 0:
        return f"{day} (today)"
    return f"{day} ({-days} day{'' if days == -1 else 's'} ago)"

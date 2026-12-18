"""How old this copy's deprecation data is.

The release workflow writes the day it built a release into data/RELEASED, and every copy
installed from PyPI carries it. A copy run from the repository has no such file and says
nothing. Nothing here goes online: the age comes from the date in the package.
"""

from __future__ import annotations

from datetime import date
from importlib import resources

STALE_AFTER = 30  # days before `check` suggests an upgrade
UPGRADE = "pipx upgrade deprecify, or uv tool upgrade deprecify"


def released() -> date | None:
    """The day this copy's data was released, if it came from a release."""
    try:
        text = (resources.files("deprecify.deprecations") / "data" / "RELEASED").read_text(
            encoding="utf-8"
        )
        return date.fromisoformat(text.strip())
    except (OSError, ValueError):
        return None


def stale_note(today: date | None = None, when: date | None = None) -> str | None:
    """A line for the report when the data is more than a month old, else None."""
    when = when or released()
    if when is None:
        return None
    days = ((today or date.today()) - when).days
    if days <= STALE_AFTER:
        return None
    return (f"This copy's deprecation data is from {when:%d %b %Y}, {days} days ago. "
            f"Newer shutdowns may be missing: {UPGRADE}.")  # fmt: skip

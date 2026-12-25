"""What changed between one saved day and the next: new problems, and the ones that went away."""

from __future__ import annotations

NAMED = 50  # problems named for each day; the counts are always whole


def _moved(before: dict, after: dict) -> list[dict]:
    """The problems in `after` that aren't in `before`, the costliest first."""
    new = [{"id": name, **about} for name, about in after.items() if name not in before]
    return sorted(new, key=lambda p: (-p.get("cost", 0), p["id"]))


def changes(days: list[dict]) -> list[dict]:
    """Every day with its score, its counts and what moved it. The first day has nothing to be
    compared with, so nothing on it counts as new."""
    told, before = [], None
    for day in days:
        now = day["problems"]
        new = _moved(before, now) if before is not None else []
        gone = _moved(now, before) if before is not None else []
        told.append(
            {
                **{key: value for key, value in day.items() if key != "problems"},
                "new": new[:NAMED],
                "new_count": len(new),
                "gone": gone[:NAMED],
                "gone_count": len(gone),
            }
        )
        before = now
    return told

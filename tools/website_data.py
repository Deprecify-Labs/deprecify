"""Write the website's data from the knowledge base, so the two can't disagree.

    uv run python tools/website_data.py

Every deprecation with a date since 2025, for the timeline on the home page. A test fails when
website/src/content/deadlines.json is out of date; run this and commit the result.
"""

from __future__ import annotations

import json
from pathlib import Path

from deprecify.deprecations import load
from deprecify.known_apis import PROVIDER_INFO

OUTPUT = Path(__file__).parent.parent / "website" / "src" / "content" / "deadlines.json"
FIRST_YEAR = 2025


def deadlines() -> str:
    """One entry per line, so a change to the knowledge base is a readable diff."""
    entries = [e for e in load().entries if e.sunset and e.sunset.year >= FIRST_YEAR]
    lines = [
        json.dumps(
            {
                "date": entry.sunset.isoformat(),
                "api": PROVIDER_INFO[entry.provider].title.split(" (")[0],
                "title": entry.title,
                "source": entry.source,
            },
            ensure_ascii=False,
        )
        for entry in sorted(entries, key=lambda e: (e.sunset, e.id))
    ]
    return "[\n  " + ",\n  ".join(lines) + "\n]\n"


if __name__ == "__main__":
    OUTPUT.write_text(deadlines(), encoding="utf-8")
    print(f"wrote {OUTPUT}")

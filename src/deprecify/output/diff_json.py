"""`deprecify diff` as JSON."""

from __future__ import annotations

import json
from dataclasses import asdict

from deprecify.openapi import LEVELS, DiffReport


def render(report: DiffReport, code: dict | None = None) -> str:
    changes = [
        {**asdict(change), "sunset": change.sunset.isoformat() if change.sunset else None}
        for change in report.changes
    ]
    data = {
        "old": {"source": report.old, "version": report.old_version},
        "new": {"source": report.new, "version": report.new_version},
        "summary": {level: len(report.of(level)) for level in LEVELS},
        "changes": changes,
    }
    if code is not None:
        data["code"] = code
    return json.dumps(data, indent=2) + "\n"

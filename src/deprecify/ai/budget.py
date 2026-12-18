"""What AI fixes may cost: a limit for this run, and one for the calendar month.

Spending is kept in a small file in the user's config folder (deprecify/spend.json), by
month. Each fix is priced at its most before it is sent, and skipped if that could break
either limit; what it actually cost is recorded after.
"""

from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path

MONTHLY_CAP = 20.00  # dollars, unless DEPRECIFY_MONTHLY_CAP or --monthly-cap says otherwise


def ledger() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "deprecify" / "spend.json"


def _month() -> str:
    return date.today().strftime("%Y-%m")


def spent_this_month(path: Path | None = None) -> float:
    path = path or ledger()
    try:
        return float(json.loads(path.read_text(encoding="utf-8")).get(_month(), 0.0))
    except (OSError, ValueError, AttributeError):
        return 0.0


class Budget:
    def __init__(self, run_cap: float, monthly_cap: float, path: Path | None = None) -> None:
        self.run_cap, self.monthly_cap, self.path = run_cap, monthly_cap, path or ledger()
        self.spent = 0.0

    def refuses(self, most: float) -> str | None:
        """Why a fix that can cost up to `most` dollars can't be afforded; None if it can."""
        if self.spent + most > self.run_cap:
            return f"it could cost up to ${most:.2f}, and this run's limit is ${self.run_cap:.2f}"
        month = spent_this_month(self.path)
        if month + most > self.monthly_cap:
            return (f"it could cost up to ${most:.2f}; ${month:.2f} of this month's "
                    f"${self.monthly_cap:.2f} limit is spent")  # fmt: skip
        return None

    def charge(self, cost: float) -> None:
        self.spent += cost
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        data[_month()] = round(float(data.get(_month(), 0.0)) + cost, 6)
        self.path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

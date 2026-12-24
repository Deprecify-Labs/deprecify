"""The finished comparison as one plain dictionary: what --format json prints, the reports and
the dashboard show, and what is saved for later."""

from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import median

from deprecify.compare import verdict as rules
from deprecify.compare.answers import private_folder
from deprecify.compare.cost import Price, dollars
from deprecify.compare.model import BROKE, FAILED, STEADY, UNCHECKED, WORSE, Row, Side
from deprecify.compare.plan import Plan

FOLDER = Path(".deprecify") / "compare"  # where the dashboard looks, inside the project
SHOWN = 4000  # characters kept of each prompt and answer
VERSION = 1


def summarise(plan: Plan, rows: list[Row], prices: dict[str, Price], *, name: str,
              stopped: str = "", spent: float = 0.0, notes: tuple = (),
              example: bool = False) -> dict:  # fmt: skip
    scored = [r for r in rows if r.state not in (FAILED, UNCHECKED)]
    verdict, reasons = rules.decide(rows, plan.margin, stopped)
    mean, low, high = rules.spread(scored)
    old, new = (_model(m, [getattr(r, s) for r in rows], [getattr(r, s) for r in scored], prices)
                for m, s in ((plan.old, "old"), (plan.new, "new")))  # fmt: skip
    notes = list(notes)
    if scored and old["pass_rate"] < rules.WEAK:
        notes.append(f"{plan.old} itself passes only {old['pass_rate']:.0%}: check the prompts' "
                     "`expect` before trusting this")  # fmt: skip
    recovered = sum(r.state == STEADY and r.again is not None for r in rows)
    if recovered:
        notes.append(f"{recovered} more looked broken, and passed when run again")
    errors = Counter(e for r in rows for s in (r.old, r.new) for e in s.errors)
    notes += [f"{count} calls not counted: {error}" for error, count in errors.most_common(3)]
    return {
        "version": VERSION, "name": name, "example": example,
        "date": datetime.now().astimezone().isoformat("T", "seconds"),
        "verdict": verdict, "reasons": reasons, "old": old, "new": new,
        "prompts": len(rows), "checked": len(scored), "runs": plan.runs, "margin": plan.margin,
        "difference": round(mean, 4) if scored else None,
        "range": [round(low, 4), round(high, 4)] if scored else None,
        "could_miss": round(rules.could_miss(len(scored)), 4), "spent": round(spent, 4),
        "notes": notes, "items": [_item(row) for row in rows],
    }  # fmt: skip


def _model(name: str, sides: list[Side], scored: list[Side], prices: dict[str, Price]) -> dict:
    answers = [a for side in sides for a in side.answers]
    real = [a for a in answers if a.seconds]
    cost = [dollars(prices[name], a.tokens_in, a.tokens_out) for a in answers if name in prices]
    return {
        "model": name,
        "versions": sorted({a.model for a in answers if a.model}),
        "pass_rate": round(sum(s.rate for s in scored) / len(scored), 4) if scored else None,
        "refused": sum(a.refused for a in answers),
        "seconds": round(median(a.seconds for a in real), 2) if real else None,
        "cost_per_1000": round(1000 * sum(cost) / len(cost), 4) if cost else None,
    }


def _item(row: Row) -> dict:
    prompt, wrong = row.prompt, row.state in (BROKE, WORSE)
    asked = next((m["content"] for m in reversed(prompt.messages) if m["role"] == "user"), None)
    found = {"id": prompt.id, "critical": prompt.critical, "state": row.state,
             "prompt": (asked or "")[:SHOWN], "rerun": row.again is not None}  # fmt: skip
    for name, side in (("old", row.old), ("new", row.new)):
        shown = side.example(wrong and name == "new")
        answer, reasons = shown or (None, [])
        text = answer.text if answer else ""
        if answer and answer.tools:
            text = "\n".join([text, *(f"{t['name']}({t['arguments']})" for t in answer.tools)])
        found[name] = {"passed": side.passed, "runs": len(side.answers),
                       "answer": text.strip()[:SHOWN], "wrong": reasons}  # fmt: skip
    return found


def save(result: dict, root: Path = Path()) -> Path:
    """Keep the latest result of each comparison for `deprecify ui`, out of Git."""
    parts = (result["name"], result["old"]["model"], result["new"]["model"])
    name = "--".join(re.sub(r"[^\w.-]+", "-", part).strip(".-") or "x" for part in parts)
    path = private_folder(root / FOLDER) / f"{name[:150]}.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n",
                    encoding="utf-8", errors="replace")  # fmt: skip
    return path

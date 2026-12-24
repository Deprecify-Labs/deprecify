"""The dashboard's "Model changes" page: comparisons `deprecify compare` saved in this folder,
and the retiring models in this code that have one named replacement to compare with."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

from starlette.requests import Request
from starlette.responses import JSONResponse

from deprecify.compare.result import FOLDER, VERSION
from deprecify.deprecations.loader import load
from deprecify.ui.state import State

MOST_FILES, MOST_BYTES = 50, 30_000_000
NUMBER = (float, int, type(None))
MODEL = {"model": str, "versions": list, "pass_rate": NUMBER, "refused": int,
         "seconds": NUMBER, "cost_per_1000": NUMBER}  # fmt: skip
RESULT = {"name": str, "date": str, "verdict": str, "reasons": list, "old": dict, "new": dict,
          "prompts": int, "checked": int, "runs": int, "margin": (float, int), "notes": list,
          "difference": NUMBER, "range": (list, type(None)),
          "could_miss": (float, int), "items": list}  # fmt: skip
SIDE = {"passed": int, "runs": int, "answer": str, "wrong": list}
ITEM = {"id": str, "critical": bool, "state": str, "prompt": str, "old": dict, "new": dict}


def _fits(data: object, shape: dict) -> bool:
    return isinstance(data, dict) and all(isinstance(data.get(k), t) for k, t in shape.items())


def _valid(data: object) -> bool:
    """Whether a file really is a saved comparison: anyone can put one in a repository."""
    return (_fits(data, RESULT) and data.get("version") == VERSION
            and all(_fits(data[side], MODEL) for side in ("old", "new"))
            and all(_fits(i, ITEM) and _fits(i["old"], SIDE) and _fits(i["new"], SIDE)
                    for i in data["items"]))  # fmt: skip


def results(root: Path) -> list[dict]:
    """The saved comparisons, newest first."""
    folder = (root / FOLDER).resolve()
    if not folder.is_relative_to(root.resolve()):
        return []  # a link that leads outside the folder
    found = []
    for path in sorted(folder.glob("*.json"))[:MOST_FILES]:
        try:
            if path.is_symlink() or path.stat().st_size > MOST_BYTES:
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError):
            continue
        if _valid(data):
            found.append({**data, "file": path.stem})
    return sorted(found, key=lambda r: r["date"], reverse=True)


def switches(state: State) -> list[dict]:
    """Retiring models this code names, with the model to move to; the soonest first."""
    known, found = load(), {}
    for finding in (state.data or {}).get("check", {}).get("findings", []):
        for site in finding["sites"]:
            old = site["symbol"]
            if site["kind"] not in ("literal", "config") or not (new := known.final(old)):
                continue
            row = found.setdefault(old, {"old": old, "new": new, "provider": finding["provider"],
                                         "sunset": finding["sunset"], "places": 0,
                                         "days_left": finding["days_left"]})  # fmt: skip
            row["places"] += 1
    return sorted(found.values(), key=lambda r: (r["days_left"] is None, r["days_left"] or 0,
                                                 r["old"]))  # fmt: skip


def comparisons(state: State) -> Callable[[Request], JSONResponse]:
    def answer(request: Request) -> JSONResponse:
        return JSONResponse({"results": results(state.root), "switches": switches(state)})

    return answer

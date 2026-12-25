"""What the page can change: the project's choices (deprecify.toml) and this computer's
settings. A saved report can change nothing."""

from __future__ import annotations

from dataclasses import asdict
from datetime import date, timedelta

from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from deprecify import settings
from deprecify.audit.choices import Ignore
from deprecify.audit.choices_edit import save, with_ignore, with_skip, without_ignore
from deprecify.ui.state import State

DAYS = (30, 90)
MAX_REASON, MAX_PATTERNS, MAX_PATTERN = 300, 100, 200


def _ignore(state: State, body: dict) -> None:
    problem, days = state.problem(str(body.get("problem", ""))), body.get("days")
    reason = str(body.get("reason", "")).strip()[:MAX_REASON]
    if problem is None:
        raise ValueError("there is no problem with that id in the last scan")
    if days is not None and days not in DAYS:
        raise ValueError(f"days must be one of {DAYS}, or left out")
    until = date.today() + timedelta(days=days) if days else None
    item = Ignore(problem.id, reason, until, "" if days else problem.state(), problem.title)
    choices = state.choices()
    _usable(choices)
    choices.ignore = [i for i in choices.ignore if i.problem != problem.id] + [item]
    save(state.root, choices, lambda text: with_ignore(text, item))


def _unignore(state: State, body: dict) -> None:
    choices, wanted = state.choices(), str(body.get("problem", ""))
    _usable(choices)
    choices.ignore = [i for i in choices.ignore if i.problem != wanted]
    save(state.root, choices, lambda text: without_ignore(text, wanted))


def _skip(state: State, body: dict) -> None:
    skip = body.get("skip")
    if not isinstance(skip, list) or len(skip) > MAX_PATTERNS:
        raise ValueError(f"skip: a list of up to {MAX_PATTERNS} folders")
    if not all(isinstance(p, str) and 0 < len(p.strip()) <= MAX_PATTERN for p in skip):
        raise ValueError(f"each folder must be 1 to {MAX_PATTERN} characters")
    choices = state.choices()
    _usable(choices)
    choices.skip = [p.strip().rstrip("/") for p in skip]
    save(state.root, choices, lambda text: with_skip(text, choices.skip))


def _settings(state: State, body: dict) -> None:
    settings.save(settings.changed(settings.load(), body))


def _usable(choices) -> None:
    if choices.error:
        raise ValueError(f"{choices.error}. Correct the file first")


def _route(path: str, state: State, change) -> Route:
    async def run(request: Request) -> Response:
        if not state.live and change is not _settings:
            return JSONResponse({"error": "this is a saved report"}, status_code=409)
        try:
            body = await request.json()
            if not isinstance(body, dict):
                raise ValueError("expected a JSON object")
            await run_in_threadpool(change, state, body)
        except (ValueError, TypeError) as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)
        except OSError as exc:  # a read-only folder, or a full disk
            return JSONResponse({"error": f"couldn't save: {exc.strerror}"}, status_code=409)
        if change is not _settings:
            await run_in_threadpool(state.settle)
        return JSONResponse({"ok": True})

    return Route(path, run, methods=["POST"])


def routes(state: State) -> list[Route]:
    changes = {"ignore": _ignore, "unignore": _unignore, "skip": _skip, "settings": _settings}
    current = Route("/api/settings", lambda request: JSONResponse(asdict(settings.load())))
    return [current, *(_route(f"/api/{name}", state, change) for name, change in changes.items())]

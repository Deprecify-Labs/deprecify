"""The dashboard's web app. Every /api/ call needs the access token; the page needs none.

The token travels in an `Authorization` header, never in a cookie, so another site open
in the same browser can't make requests that carry it. Requests for any other host name
are refused, which stops DNS rebinding.
"""

from __future__ import annotations

import secrets
from importlib import resources

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse, Response
from starlette.routing import Route

from deprecify.ui.ai_key import ai_key
from deprecify.ui.comparisons import comparisons
from deprecify.ui.state import State

ASSETS = {
    "index.html": "text/html; charset=utf-8",
    "app.js": "text/javascript; charset=utf-8",
    "models.js": "text/javascript; charset=utf-8",
    "app.css": "text/css; charset=utf-8",
    "icon.svg": "image/svg+xml",
}
HEADERS = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; object-src 'none'; "
    "base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Cache-Control": "no-store",
}
MAX_PATTERNS, MAX_PATTERN = 100, 200


def _asset(name: str) -> Response:
    body = (resources.files("deprecify.ui") / "static" / name).read_bytes()
    return Response(body, media_type=ASSETS[name])


def create_app(state: State, token: str, hosts: set[str] | None) -> Starlette:
    """`hosts`: the Host headers to accept, such as "127.0.0.1:8787"; None accepts any."""

    async def guard(request: Request, call_next) -> Response:
        if hosts is not None and request.headers.get("host", "") not in hosts:
            return PlainTextResponse("Unknown host", status_code=400, headers=HEADERS)
        if request.url.path.startswith("/api/"):
            given = request.headers.get("authorization", "").removeprefix("Bearer ")
            if not secrets.compare_digest(given.encode(), token.encode()):
                return JSONResponse({"error": "token"}, status_code=401, headers=HEADERS)
        response = await call_next(request)
        response.headers.update(HEADERS)
        return response

    async def asset(request: Request) -> Response:
        name = request.path_params["name"]
        return _asset(name) if name in ASSETS else PlainTextResponse("Not found", 404)

    async def status(request: Request) -> Response:
        return JSONResponse(state.status())

    async def report(request: Request) -> Response:
        if state.data is None:
            return JSONResponse(state.status(), status_code=503 if state.error else 202)
        return JSONResponse({"status": state.status(), **state.data})

    async def rescan(request: Request) -> Response:
        try:
            exclude = (await request.json()).get("exclude", state.exclude)
        except (ValueError, AttributeError):
            return JSONResponse({"error": "expected a JSON object"}, status_code=400)
        valid = isinstance(exclude, list) and len(exclude) <= MAX_PATTERNS
        if not valid or not all(isinstance(p, str) and 0 < len(p) <= MAX_PATTERN for p in exclude):
            return JSONResponse({"error": "exclude: up to 100 short patterns"}, status_code=400)
        started = state.rescan([p.strip() for p in exclude if p.strip()])
        return JSONResponse(state.status(), 202 if started else 409)

    def code(request: Request) -> Response:
        file, line = request.query_params.get("file", ""), request.query_params.get("line", "")
        found = state.snippet(file, int(line)) if line.isdigit() else None
        return JSONResponse(found or {"error": "not found"}, 200 if found else 404)

    routes = [
        Route("/", lambda request: _asset("index.html")),
        Route("/assets/{name}", asset),
        Route("/api/status", status),
        Route("/api/report", report),
        Route("/api/rescan", rescan, methods=["POST"]),
        Route("/api/code", code),
        Route("/api/comparisons", comparisons(state)),
        Route("/api/ai-key", ai_key, methods=["GET", "POST", "DELETE"]),
    ]
    return Starlette(routes=routes, middleware=[Middleware(BaseHTTPMiddleware, dispatch=guard)])

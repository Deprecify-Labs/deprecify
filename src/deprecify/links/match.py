"""Which operation a call site uses: raw HTTP calls by their URL, SDK calls by name."""

from __future__ import annotations

from urllib.parse import urlsplit

from deprecify.links.routes import Route, Routes
from deprecify.links.sdk import sdk_route
from deprecify.models import CallSite


def _best(found: list[Route]) -> Route | None:
    if not found:
        return None
    most = max(route.literals for route in found)
    best = [route for route in found if route.literals == most]
    return best[0] if len(best) == 1 else None


def _paths(url: str, routes: Routes) -> list[str]:
    """The URL's path with each server's base path taken off; [] for another host."""
    parts = urlsplit(url)
    host, path = (parts.hostname or "").lower(), parts.path or "/"
    paths = [] if routes.bases else [path]
    for base_host, prefix in routes.bases:
        if base_host and base_host != host:
            continue
        if not prefix or path == prefix or path.startswith(prefix + "/"):
            paths.append(path[len(prefix) :] or "/")
    return paths


def served(site: CallSite, routes: Routes) -> bool:
    """Whether a raw HTTP call goes to one of the spec's servers."""
    return bool(_paths(site.symbol.partition(" ")[2], routes))


def http_route(site: CallSite, routes: Routes) -> Route | None:
    method, _, url = site.symbol.partition(" ")
    paths = _paths(url, routes)
    found = [
        route
        for route in routes.routes
        if method == route.method and any(route.pattern.fullmatch(p) for p in paths)
    ]
    return _best(found)


def route_of(site: CallSite, routes: Routes) -> Route | None:
    if site.kind == "http":
        return http_route(site, routes)
    return sdk_route(site, routes) if site.kind == "call" else None

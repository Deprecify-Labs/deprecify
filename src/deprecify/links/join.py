"""Which places in the code each breaking change or deprecation reaches."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from deprecify.links.match import route_of, served
from deprecify.links.reader import SentReader
from deprecify.links.routes import Routes, build
from deprecify.links.sdk import calls_api
from deprecify.links.sent import status
from deprecify.models import CallSite, ScanReport
from deprecify.openapi import BREAKING, DEPRECATION, Change, DiffReport


@dataclass(frozen=True)
class Place:
    file: str
    line: int
    symbol: str
    status: str  # "sends it", "may send it", "doesn't send it", "may not send it", "calls it"


@dataclass
class Reach:
    change: Change
    places: list[Place] = field(default_factory=list)


@dataclass
class CodeReport:
    root: str
    provider: str | None  # whose calls were looked at; None: raw HTTP calls only
    linked: int = 0  # calls matched to an operation in either spec
    unlinked: int = 0  # calls to the same API that matched none
    reaches: list[Reach] = field(default_factory=list)


def _sites(scan: ScanReport, routes: Routes, provider: str | None) -> list[CallSite]:
    """Calls to this spec's API: the provider's SDK and raw HTTP calls, or, when the
    provider isn't known, raw HTTP calls to the spec's servers."""
    sites = []
    for usage in scan.apis:
        if provider is not None and usage.provider != provider:
            continue
        for site in usage.call_sites:
            http = site.kind == "http" and served(site, routes)
            if http or (site.kind == "call" and provider is not None and calls_api(site)):
                sites.append(site)
    return sites


def link(
    report: DiffReport, old: dict, new: dict, scan: ScanReport, provider: str | None = None
) -> CodeReport:
    routes = build(new, old)
    provider = provider or routes.provider
    out = CodeReport(scan.root, provider)
    by_route: dict[str, list[CallSite]] = {}
    for site in _sites(scan, routes, provider):
        route = route_of(site, routes)
        if route is None:
            out.unlinked += 1
            continue
        out.linked += 1
        by_route.setdefault(route.key, []).append(site)
    reader = SentReader(scan.root)
    for change in report.changes:
        if change.level not in (BREAKING, DEPRECATION) or not change.operation:
            continue
        key = re.sub(r"{[^}]+}", "{}", change.operation)
        reach = Reach(change)
        for site in by_route.get(key, ()):
            how = status(change, reader.sent(site))
            if how is not None:
                reach.places.append(Place(site.file, site.line, site.symbol, how))
        if reach.places:
            out.reaches.append(reach)
    return out

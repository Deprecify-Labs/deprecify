"""Which call sites an entry matches, and where to point when the code never calls the SDK."""

from __future__ import annotations

from pathlib import Path

from deprecify.deprecations.model import Deprecation
from deprecify.deprecations.patterns import matches_symbol, matches_url, site_symbol
from deprecify.models import ApiUsage, CallSite


def hits(entry: Deprecation, ecosystem: str, site: CallSite) -> bool:
    if site.kind == "http":
        url = site.symbol.split(" ", 1)[-1]
        return any(matches_url(pattern, url) for pattern in entry.symbols.get("http", ()))
    symbol = site_symbol(site)
    return any(matches_symbol(pattern, symbol) for pattern in entry.symbols.get(ecosystem, ()))


def manifest_site(root: Path, usage: ApiUsage) -> list[CallSite]:
    """Where a dependency is declared, for an SDK the code never calls."""
    dep = usage.declared or usage.locked
    if dep is None:
        return []
    line = 1
    try:
        lines = (root / dep.source).read_text(encoding="utf-8", errors="replace").splitlines()
        line = next((n for n, text in enumerate(lines, 1) if dep.name in text), 1)
    except OSError:
        pass
    return [CallSite(dep.source, line, dep.name, "dependency")]

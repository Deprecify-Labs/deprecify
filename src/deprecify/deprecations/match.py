"""Match what a scan found against the knowledge base."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from deprecify.deprecations.deadlines import BUCKETS, bucket
from deprecify.deprecations.literals import prefix_allowed
from deprecify.deprecations.model import Deprecation, Finding, KnowledgeBase
from deprecify.deprecations.patterns import matches_symbol, matches_url, site_symbol
from deprecify.known_apis import MAVEN, NPM, PROVIDER_INFO, PYPI
from deprecify.known_apis.model import AI_MEDIA, AI_MODELS, AI_TOOLS
from deprecify.models import ApiUsage, CallSite, ScanReport

ECOSYSTEM_OF = {"Python": PYPI, "JavaScript": NPM, "TypeScript": NPM, "Java": MAVEN}
_AI = {AI_MODELS, AI_MEDIA, AI_TOOLS}


def _hits(entry: Deprecation, ecosystem: str, site: CallSite) -> bool:
    if site.kind == "http":
        url = site.symbol.split(" ", 1)[-1]
        return any(matches_url(pattern, url) for pattern in entry.symbols.get("http", ()))
    symbol = site_symbol(site)
    return any(matches_symbol(pattern, symbol) for pattern in entry.symbols.get(ecosystem, ()))


def _manifest_site(root: Path, usage: ApiUsage) -> list[CallSite]:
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


def find(
    report: ScanReport,
    knowledge_base: KnowledgeBase,
    literals: list[tuple[str, str, CallSite]],
    as_of: date,
) -> list[Finding]:
    """Findings, most urgent first. Model IDs count only in repositories that use AI APIs."""
    findings: dict[str, Finding] = {}

    def add(entry: Deprecation, ecosystem: str, sites: list[CallSite]) -> None:
        finding = findings.setdefault(entry.id, Finding(entry))
        finding.ecosystems.add(ecosystem)
        finding.sites.extend(sites)

    by_provider: dict[str, list[Deprecation]] = {}
    for entry in knowledge_base.entries:
        by_provider.setdefault(entry.provider, []).append(entry)

    for usage in report.apis:
        for entry in by_provider.get(usage.provider, ()):
            if usage.ecosystem in entry.sdks:  # the whole SDK is affected
                sites = usage.call_sites or _manifest_site(Path(report.root), usage)
                add(entry, usage.ecosystem, sites)
                continue
            hits = [site for site in usage.call_sites if _hits(entry, usage.ecosystem, site)]
            if hits:
                add(entry, usage.ecosystem, hits)

    uses_ai = any(PROVIDER_INFO[u.provider].category in _AI for u in report.apis)
    files: dict[str, set[str]] = {}  # provider -> files that use it
    for usage in report.apis:
        files.setdefault(usage.provider, set()).update(s.file for s in usage.call_sites)
    for language, prefix, site in literals if uses_ai else ():
        for entry in knowledge_base.models.get(site.symbol, ()):
            if not prefix_allowed(entry.provider, prefix):
                continue
            if not entry.shared_ids or site.file in files.get(entry.provider, ()):
                add(entry, ECOSYSTEM_OF.get(language, PYPI), [site])

    for finding in findings.values():
        unique = {(s.file, s.line, s.symbol): s for s in finding.sites}
        finding.sites = sorted(unique.values(), key=lambda s: (s.file, s.line, s.symbol))
    return sorted(
        findings.values(),
        key=lambda f: (
            BUCKETS.index(bucket(f.deprecation, as_of)),
            f.deprecation.sunset or date.max,
            f.deprecation.id,
        ),
    )

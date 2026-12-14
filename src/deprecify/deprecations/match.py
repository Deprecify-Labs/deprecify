"""Match what a scan found against the knowledge base."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from deprecify.deprecations.deadlines import BUCKETS, bucket
from deprecify.deprecations.hits import hits, manifest_site
from deprecify.deprecations.literals import prefix_allowed
from deprecify.deprecations.model import Deprecation, Finding, KnowledgeBase
from deprecify.deprecations.versions import pinned, satisfies
from deprecify.known_apis import MAVEN, NPM, PROVIDER_INFO, PYPI
from deprecify.known_apis.model import AI_MEDIA, AI_MODELS, AI_TOOLS
from deprecify.models import CallSite, ScanReport

ECOSYSTEM_OF = {
    "Python": PYPI,
    "JavaScript": NPM,
    "TypeScript": NPM,
    "Java": MAVEN,
    "Config": "config",
}
_AI = {AI_MODELS, AI_MEDIA, AI_TOOLS}


def find(
    report: ScanReport,
    knowledge_base: KnowledgeBase,
    literals: list[tuple[str, str, CallSite]],
    as_of: date,
) -> list[Finding]:
    """Findings, most urgent first. Model IDs count only in repositories that use AI APIs."""
    findings: dict[str, Finding] = {}

    def add(entry: Deprecation, ecosystem: str, sites: list[CallSite], pin=None) -> None:
        finding = findings.setdefault(entry.id, Finding(entry))
        finding.ecosystems.add(ecosystem)
        finding.sites.extend(sites)
        if pin is not None:
            finding.pinned[ecosystem] = pin

    by_provider: dict[str, list[Deprecation]] = {}
    for entry in knowledge_base.entries:
        by_provider.setdefault(entry.provider, []).append(entry)

    for usage in report.apis:
        pin = pinned(usage)
        for entry in by_provider.get(usage.provider, ()):
            spec = entry.versions.get(usage.ecosystem)
            if spec and pin and not satisfies(pin[1], spec):
                continue  # the pinned version isn't one this entry is about
            if usage.ecosystem in entry.sdks:  # the whole SDK is affected
                sites = usage.call_sites or manifest_site(Path(report.root), usage)
                add(entry, usage.ecosystem, sites, pin)
                continue
            found = [s for s in usage.call_sites if hits(entry, usage.ecosystem, s)]
            if found:
                add(entry, usage.ecosystem, found, pin)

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

"""`deprecify scan` as one self-contained HTML page."""

from __future__ import annotations

from deprecify.models import ScanReport
from deprecify.output.html import esc, page, sites_table
from deprecify.output.labels import LANGUAGE, files_line, plural, requirement


def _usage(usage) -> str:
    language = LANGUAGE.get(usage.ecosystem, usage.ecosystem)
    versions = []
    if usage.declared:
        versions.append(f"declared {requirement(usage.declared)} ({usage.declared.source})")
    if usage.locked:
        locked = usage.locked.specifier.removeprefix("==")
        versions.append(f"locked {locked} ({usage.locked.source})")
    uses = sum(1 for site in usage.call_sites if site.kind != "import")
    rows = [(f"{s.file}:{s.line}", s.symbol, s.kind) for s in usage.call_sites]
    return (
        f"<details><summary><span class='title'>{esc(usage.provider)}</span> "
        f"<span class='meta'>({esc(language)})</span>"
        f"<div class='meta'>{esc(' · '.join(versions) or 'not declared in a manifest')} · "
        f"{plural(uses, 'use')}</div></summary>"
        f"<div class='body'>{sites_table(rows)}</div></details>"
    )


def render(report: ScanReport) -> str:
    subtitle = f"{report.root} · {files_line(report.files_scanned, report.languages)}"
    body = f"<h2>{esc(plural(len(report.apis), 'API'))} found</h2>"
    if not report.apis:
        body += "<p class='empty'>No known API SDKs found.</p>"
    body += "".join(_usage(usage) for usage in report.apis)
    return page("Deprecify scan", subtitle, body)

"""The dashboard's data: what `scan --json` and `check --json` print, plus a row per API."""

from __future__ import annotations

from deprecify.deprecations import BUCKETS, CheckReport, bucket
from deprecify.deprecations.versions import pinned
from deprecify.models import ApiUsage
from deprecify.output import check_json
from deprecify.output.labels import LANGUAGE, requirement


def to_dict(report: CheckReport) -> dict:
    scan, check = report.scan.to_dict(), check_json.to_dict(report)
    return {"scan": scan, "check": check, "apis": apis(report)}


def _rank(worst: str | None) -> int:
    return BUCKETS.index(worst) if worst else len(BUCKETS)


def _row(report: CheckReport, usage: ApiUsage) -> dict:
    findings = [
        f
        for f in report.findings
        if f.deprecation.provider == usage.provider and usage.ecosystem in f.ecosystems
    ]
    buckets = [bucket(f.deprecation, report.as_of) for f in findings]
    pin = pinned(usage)
    return {
        "id": f"{usage.ecosystem}:{usage.provider}",
        "provider": usage.provider,
        "package": usage.package,
        "ecosystem": usage.ecosystem,
        "language": LANGUAGE.get(usage.ecosystem, usage.ecosystem),
        "declared": requirement(usage.declared) if usage.declared else None,
        "version": pin[1] if pin else None,
        "places": len(usage.call_sites),
        "files": len({site.file for site in usage.call_sites}),
        "worst": min(buckets, key=BUCKETS.index) if buckets else None,
        "findings": [f.deprecation.id for f in findings],
    }


def apis(report: CheckReport) -> list[dict]:
    """One row per API and language: the most urgent deadline first, then the most used."""
    rows = [_row(report, usage) for usage in report.scan.apis]
    return sorted(rows, key=lambda r: (_rank(r["worst"]), -r["places"], r["provider"], r["id"]))

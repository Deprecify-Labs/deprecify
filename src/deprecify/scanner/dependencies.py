"""Attach what manifests declare and lockfiles pin to the APIs a scan found."""

from __future__ import annotations

from pathlib import Path

from deprecify.known_apis import KnownApi, match_package
from deprecify.models import ApiUsage, ScanReport
from deprecify.scanner.manifests import read_manifests

Usages = dict[tuple[str, str], ApiUsage]  # (ecosystem, provider) -> what was found


def usage_for(usages: Usages, api: KnownApi) -> ApiUsage:
    key = (api.ecosystem, api.provider)
    if key not in usages:
        usages[key] = ApiUsage(api.provider, api.package, api.ecosystem)
    return usages[key]


def attach_dependencies(report: ScanReport, usages: Usages, root: Path, manifests: list[Path]):
    """Read every manifest, record declared and locked versions, and finish the report."""
    deps, errors = read_manifests(root, manifests)
    report.errors.extend(errors)
    for dep in sorted(deps, key=lambda d: d.locked):  # declared first, then lockfiles
        api = match_package(dep.name, dep.ecosystem)
        if api is None:
            continue
        if dep.locked:
            # Lockfiles list every transitive package. Only attach the pinned version
            # to APIs the code uses or a manifest declares, so they don't add noise.
            usage = usages.get((api.ecosystem, api.provider))
            if usage is not None and usage.locked is None:
                usage.locked = dep
            continue
        usage = usage_for(usages, api)
        if usage.declared is None:
            usage.declared = dep

    for usage in usages.values():
        usage.call_sites.sort(key=lambda site: (site.file, site.line))
    report.apis = sorted(usages.values(), key=lambda u: (u.provider, u.ecosystem))

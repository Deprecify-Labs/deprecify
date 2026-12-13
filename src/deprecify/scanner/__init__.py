"""Scan a repository for the APIs its code depends on."""

from __future__ import annotations

import os
from pathlib import Path

from deprecify.known_apis import BY_PACKAGE, normalise_package
from deprecify.models import ApiUsage, ScanReport
from deprecify.scanner.manifests import is_manifest, read_manifests
from deprecify.scanner.python import scan_source

SKIP_DIRS = {
    ".git",
    ".hg",
    ".venv",
    "venv",
    "env",
    ".env",
    "node_modules",
    "__pycache__",
    "build",
    "dist",
    "site-packages",
    ".tox",
    ".nox",
    ".mypy_cache",
    ".ruff_cache",
    ".pytest_cache",
}


def _walk(root: Path) -> tuple[list[Path], list[Path]]:
    sources, manifests = [], []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if name.endswith(".py"):
                sources.append(path)
            elif is_manifest(path):
                manifests.append(path)
    return sources, manifests


def scan(root: str | os.PathLike[str]) -> ScanReport:
    """Scan every Python file and manifest under `root`."""
    root_path = Path(root).resolve()
    if not root_path.is_dir():
        raise NotADirectoryError(f"not a directory: {root}")

    sources, manifests = _walk(root_path)
    report = ScanReport(root=str(root_path), files_scanned=len(sources))
    usages: dict[str, ApiUsage] = {}

    for path in sources:
        rel = str(path.relative_to(root_path))
        try:
            text = path.read_text(encoding="utf-8")
            pairs = scan_source(text, rel)
        except (SyntaxError, UnicodeDecodeError, OSError) as exc:
            report.errors.append(f"{rel}: {exc.__class__.__name__}: {exc}")
            continue
        for api, site in pairs:
            usage = usages.setdefault(api.provider, ApiUsage(api.provider, api.package))
            usage.call_sites.append(site)

    deps, errors = read_manifests(root_path, manifests)
    report.errors.extend(errors)
    for dep in deps:
        api = BY_PACKAGE.get(normalise_package(dep.name))
        if api is None:
            continue
        usage = usages.setdefault(api.provider, ApiUsage(api.provider, api.package))
        if usage.declared is None:
            usage.declared = dep

    report.apis = sorted(usages.values(), key=lambda u: u.provider)
    return report


__all__ = ["scan"]

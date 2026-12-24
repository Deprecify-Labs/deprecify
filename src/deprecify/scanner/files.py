"""Which files to scan, and the scanner for each language."""

from __future__ import annotations

import os
from collections.abc import Callable
from fnmatch import fnmatch
from pathlib import Path

from deprecify.known_apis import KnownApi
from deprecify.models import CallSite
from deprecify.scanner import java, javascript, python
from deprecify.scanner.manifests import is_manifest
from deprecify.scanner.unread import why

SKIP_DIRS = {
    # version control and editors
    ".git",
    ".hg",
    ".svn",
    ".idea",
    ".vscode",
    # Python
    ".venv",
    "venv",
    "env",
    ".env",
    "__pycache__",
    "site-packages",
    ".tox",
    ".nox",
    ".mypy_cache",
    ".ruff_cache",
    ".pytest_cache",
    # JavaScript and TypeScript
    "node_modules",
    "bower_components",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".turbo",
    ".yarn",
    ".deprecify",  # saved model answers and comparisons
    "lcov-report",  # generated coverage HTML; a plain "coverage" folder may hold real tests
    # Java
    "target",
    ".gradle",
    "build",
    "dist",
}
MAX_FILE_BYTES = 2_000_000  # bigger source files are almost always generated or bundled

Scanner = Callable[[str, str], list[tuple[KnownApi, CallSite]]]


def language_of(name: str) -> tuple[str, Scanner] | None:
    """The language of a source file and the scanner that reads it."""
    if name.endswith(".py"):
        return "Python", python.scan_source
    if name.endswith((".d.ts", ".d.mts", ".d.cts")) or ".min." in name:
        return None  # type declarations and minified bundles
    if name.endswith((".ts", ".tsx", ".mts", ".cts")):
        return "TypeScript", javascript.scan_source
    if name.endswith((".js", ".jsx", ".mjs", ".cjs")):
        return "JavaScript", javascript.scan_source
    if name.endswith(".java"):
        return "Java", java.scan_source
    return None


def excluded(rel: str, name: str, patterns: tuple[str, ...]) -> bool:
    return any(fnmatch(name, p) or fnmatch(rel, p) for p in patterns)


def walk(
    root: Path, exclude: tuple[str, ...] = (), errors: list[str] | None = None
) -> tuple[list[Path], list[Path]]:
    """Source files and manifests under `root`, skipping SKIP_DIRS and `exclude` globs.
    A folder that can't be opened goes in `errors`, rather than being left out unsaid."""
    sources, manifests = [], []

    def unopened(exc: OSError) -> None:
        if errors is not None and exc.filename:
            errors.append(f"{Path(exc.filename).relative_to(root).as_posix()}/: {why(exc)}")

    for dirpath, dirnames, filenames in os.walk(root, onerror=unopened):
        here = Path(dirpath).relative_to(root).as_posix()
        prefix = "" if here == "." else here + "/"
        dirnames[:] = sorted(
            d for d in dirnames if d not in SKIP_DIRS and not excluded(prefix + d, d, exclude)
        )
        for name in sorted(filenames):
            if exclude and excluded(prefix + name, name, exclude):
                continue
            path = Path(dirpath) / name
            if language_of(name) is not None:
                sources.append(path)
            if is_manifest(path):  # setup.py is both source and manifest
                manifests.append(path)
    return sources, manifests

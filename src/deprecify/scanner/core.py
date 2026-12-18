"""Scan a repository: source files first, then manifests and lockfiles."""

from __future__ import annotations

import os
from collections.abc import Callable, Iterable
from pathlib import Path

from deprecify.models import ScanReport
from deprecify.scanner import java, javascript
from deprecify.scanner.dependencies import Usages, attach_dependencies, usage_for
from deprecify.scanner.files import MAX_FILE_BYTES, language_of, walk
from deprecify.scanner.unread import why

# Called with (text, path relative to the root, language) for every source file read,
# so other checks, such as finding retired model names, reuse the same pass.
SourceHook = Callable[[str, str, str], None]


def scan(
    root: str | os.PathLike[str],
    *,
    exclude: Iterable[str] = (),
    on_source: SourceHook | None = None,
) -> ScanReport:
    """Scan every Python, JavaScript, TypeScript and Java file and manifest under `root`.

    `exclude` holds glob patterns for folders or files to skip, matched against
    their names and their paths relative to `root` (e.g. "examples", "tests/*").
    """
    root_path = Path(root).resolve()
    if not root_path.is_dir():
        raise NotADirectoryError(f"not a directory: {root}")

    report = ScanReport(root=str(root_path), files_scanned=0)
    sources, manifests = walk(root_path, tuple(exclude), report.errors)
    java_classes, java_types = java.project_classes(sources)
    js_modules = javascript.project_modules(sources, root_path)
    java_methods = java.project_methods(sources, root_path)
    usages: Usages = {}

    for path in sources:
        rel = path.relative_to(root_path).as_posix()
        language, scan_source = language_of(path.name)  # type: ignore[misc]
        report.files_scanned += 1  # counted even when the file can't be read
        report.languages[language] = report.languages.get(language, 0) + 1
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                report.errors.append(f"{rel}: skipped, larger than 2 MB (likely generated)")
                continue
            text = path.read_text(encoding="utf-8-sig")  # tolerate a byte-order mark
            if on_source is not None:
                on_source(text, rel, language)
            if language == "Java":
                pairs = java.scan_source(text, rel, java_classes, java_types, java_methods)
            elif language in ("JavaScript", "TypeScript"):
                pairs = scan_source(text, rel, js_modules)
            else:
                pairs = scan_source(text, rel)
        except (SyntaxError, UnicodeDecodeError, OSError, RecursionError) as exc:
            report.errors.append(f"{rel}: {why(exc)}")
            continue
        for api, site in pairs:
            usage_for(usages, api).call_sites.append(site)

    attach_dependencies(report, usages, root_path, manifests)
    return report

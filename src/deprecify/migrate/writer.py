"""Write a migration's changes to disk."""

from __future__ import annotations

from pathlib import Path

from deprecify.migrate.model import MigrationReport


def apply(report: MigrationReport) -> MigrationReport:
    """Write each change, unless its file changed on disk since it was read."""
    for change in report.changes:
        path = Path(report.root) / change.file
        bom = path.read_bytes().startswith(b"\xef\xbb\xbf")
        if path.read_bytes().decode("utf-8-sig", errors="replace") != change.before:
            report.skipped.append(change.file)
            continue
        path.write_bytes(("\ufeff" if bom else "").encode() + change.after.encode("utf-8"))
        report.written.append(change.file)
    return report

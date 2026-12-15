"""Write a migration's changes to disk."""

from __future__ import annotations

from pathlib import Path

from deprecify import textfile
from deprecify.migrate.model import MigrationReport


def apply(report: MigrationReport) -> MigrationReport:
    """Write each change, unless its file changed on disk since it was read."""
    for change in report.changes:
        path = Path(report.root) / change.file
        raw = path.read_bytes()
        if textfile.decode(raw) != change.before:
            report.skipped.append(change.file)
            continue
        textfile.write(path, change.after, like=raw)  # same encoding and byte-order mark
        report.written.append(change.file)
    return report

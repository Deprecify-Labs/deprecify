"""Write a migration's changes to disk: all of them, or none.

A migration is usually several files that only work together, such as code moved to a new
SDK and the requirement that installs it. Writing some of them would leave a project that
works neither way, so:

* a file edited or removed since it was read stops the whole write (run again);
* a write that fails partway (a full disk, Ctrl+C) puts back the files it had written.
"""

from __future__ import annotations

from pathlib import Path

from deprecify import textfile
from deprecify.migrate.model import MigrationReport


class WriteError(OSError):
    """A write failed partway; the message says what was put back."""


def apply(report: MigrationReport) -> MigrationReport:
    """Write every change, or none. Files changed on disk go in `report.skipped`."""
    root, originals = Path(report.root), {}
    for change in report.changes:
        try:
            raw = (root / change.file).read_bytes()
        except OSError:  # removed, or now a folder
            raw = None
        if raw is None or textfile.decode(raw) != change.before:
            report.skipped.append(change.file)
        originals[change.file] = raw
    if report.skipped:
        return report
    started: list[str] = []
    try:
        for change in report.changes:
            started.append(change.file)  # first: a failed write can leave half a file
            textfile.write(root / change.file, change.after, like=originals[change.file])
    except BaseException as exc:  # Ctrl+C too: put the files back, then stop
        left = _put_back(root, started, originals)
        if not isinstance(exc, OSError):
            raise
        said = f"couldn't write {started[-1]}: {exc.strerror or exc}."
        if left:
            raise WriteError(f"{said} These may be partly changed: {', '.join(left)}") from exc
        raise WriteError(f"{said} Nothing was changed.") from exc
    report.written = [change.file for change in report.changes]
    return report


def _put_back(root: Path, files: list[str], originals: dict) -> list[str]:
    """Restore `files`; returns those that couldn't be."""
    left = []
    for file in files:
        try:
            (root / file).write_bytes(originals[file])
        except OSError:
            left.append(file)
    return left

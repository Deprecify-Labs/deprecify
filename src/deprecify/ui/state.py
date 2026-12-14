"""The dashboard's latest scan, and the code around each place it found.

The scan runs in a background thread, so the page opens at once and shows progress.
Code is only shown around the places the scan reported, and only inside the scanned folder.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from pathlib import Path

from deprecify.deprecations import check
from deprecify.scanner.files import language_of
from deprecify.ui.report import to_dict

CONTEXT = 3  # lines shown above and below a place in source code
MAX_LINE = 300  # characters kept from each line


class State:
    def __init__(self, root: Path, exclude: list[str], run: Callable = check) -> None:
        self.root, self.exclude, self._run = root.resolve(), list(exclude), run
        self._lock = threading.Lock()
        self.data: dict | None = None
        self.error: str | None = None
        self.scanning = False
        self.finished: float | None = None  # when the last scan ended, as a Unix time
        self._places: set[tuple[str, int]] = set()  # (file, line) the page may show

    def rescan(self, exclude: list[str] | None = None) -> bool:
        """Start a scan in the background. False when one is already running."""
        with self._lock:
            if self.scanning:
                return False
            self.scanning = True
            if exclude is not None:
                self.exclude = list(exclude)
        threading.Thread(target=self._scan, daemon=True).start()
        return True

    def _scan(self) -> None:
        try:
            report = self._run(self.root, exclude=self.exclude)
            data, error = to_dict(report), None
            places = {(s.file, s.line) for u in report.scan.apis for s in u.call_sites}
            places |= {(s.file, s.line) for f in report.findings for s in f.sites}
        except Exception as exc:  # shown on the page; the server keeps running
            data, error, places = None, f"{exc.__class__.__name__}: {exc}", set()
        with self._lock:
            if data is not None:
                self.data, self._places = data, places
            self.error, self.scanning, self.finished = error, False, time.time()

    def status(self) -> dict:
        state = "scanning" if self.scanning else "failed" if self.error else "ready"
        return {
            "state": state,
            "root": str(self.root),
            "exclude": self.exclude,
            "error": self.error,
            "finished": self.finished,
        }

    def snippet(self, file: str, line: int) -> dict | None:
        """The lines around a place the scan reported. Config files and manifests show
        only the line itself, so nearby settings such as keys stay off the page."""
        if (file, line) not in self._places:
            return None
        path = (self.root / file).resolve()
        if not path.is_relative_to(self.root) or not path.is_file():
            return None  # a link that leads outside the folder
        try:
            lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        except OSError:
            return None
        if line > len(lines):
            return None
        around = CONTEXT if language_of(path.name) else 0
        start = max(1, line - around)
        shown = [text[:MAX_LINE] for text in lines[start - 1 : line + around]]
        return {"file": file, "line": line, "start": start, "lines": shown}

"""Find model IDs in configuration files: .env, YAML, TOML, INI and properties files.

Values there aren't quoted the way code is (`OPENAI_MODEL=gpt-4o`, `model: gpt-4o`),
so every word-like token is looked up. Comment lines, lockfiles, package manifests,
comments at the end of a line, recorded HTTP traffic (VCR cassettes, snapshots), issue
templates and files over 256 KB (data such as model price lists) are skipped: they
aren't settings.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

from deprecify.deprecations.literals import LiteralFinder
from deprecify.models import CallSite
from deprecify.scanner.files import SKIP_DIRS, excluded

# JSON is left out: in repositories it is mostly data (datasets, exports, API recordings).
SUFFIXES = {".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".properties", ".env"}
SKIP_NAMES = {
    "pnpm-lock.yaml", "pyproject.toml", "Cargo.toml", "poetry.toml",
}  # fmt: skip
# Not settings: recorded HTTP traffic and snapshots name the model that answered, and
# issue templates give examples to people filing issues.
RECORDINGS = {"cassettes", "__snapshots__", "snapshots", "recordings", "ISSUE_TEMPLATE"}
MAX_BYTES = 256_000
_TOKEN = re.compile(r"[A-Za-z0-9][\w./:@-]*")
_COMMENTS = ("#", ";", "//")
_TRAILING_COMMENT = re.compile(r"\s#.*$")


def is_config(name: str) -> bool:
    if name in SKIP_NAMES or name.endswith((".lock", ".lock.yml", ".lock.yaml")):
        return False
    return name == ".env" or name.startswith(".env.") or Path(name).suffix in SUFFIXES


def config_files(root: Path, exclude: tuple[str, ...] = ()) -> list[Path]:
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        here = Path(dirpath).relative_to(root).as_posix()
        prefix = "" if here == "." else here + "/"
        dirnames[:] = sorted(
            d
            for d in dirnames
            if d not in SKIP_DIRS | RECORDINGS and not excluded(prefix + d, d, exclude)
        )
        found += [
            Path(dirpath) / name
            for name in sorted(filenames)
            if is_config(name) and not excluded(prefix + name, name, exclude)
        ]
    return found


def scan_configs(root: Path, exclude: tuple[str, ...], finder: LiteralFinder) -> None:
    """Add every model ID found in configuration files to `finder.sites`."""
    for path in config_files(root, exclude):
        try:
            if path.stat().st_size > MAX_BYTES:
                continue
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError):
            continue
        rel = path.relative_to(root).as_posix()
        for number, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith(_COMMENTS):
                continue
            for token in _TOKEN.findall(_TRAILING_COMMENT.sub("", line)):
                found = finder.split(token.rstrip(".:"))
                if found is not None:
                    site = CallSite(rel, number, found[1], "config")
                    finder.sites.append(("Config", found[0], site))

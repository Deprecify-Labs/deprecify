"""Requirement lines (`openai>=1.0`) and requirements*.txt files."""

from __future__ import annotations

import re
from pathlib import Path

from deprecify import textfile
from deprecify.models import Dependency

# name, optional extras, then the version specifier (if any)
_REQUIREMENT = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*(\[[^\]]*\])?\s*([^;#]*)")


def parse_requirement(line: str) -> tuple[str, str] | None:
    """Split one PEP 508 requirement string into (name, specifier)."""
    line = line.split("#", 1)[0].strip()
    if not line or line.startswith(("-", "git+", "http://", "https://")):
        return None
    match = _REQUIREMENT.match(line)
    if not match:
        return None
    return match.group(1), match.group(3).strip()


def from_requirements(lines: list[str], source: str) -> list[Dependency]:
    deps = []
    for line in lines:
        parsed = parse_requirement(line)
        if parsed:
            deps.append(Dependency(parsed[0], parsed[1], source))
    return deps


def read_requirements(path: Path, root: Path) -> list[Dependency]:
    text = textfile.read(path)  # UTF-16 too
    return from_requirements(text.splitlines(), path.relative_to(root).as_posix())


def spec_text(spec: object) -> str:
    """Poetry and Pipfile specs: "^1.0", "*" or {version = "^1.0", ...}."""
    if isinstance(spec, dict):
        spec = spec.get("version", "")
    text = str(spec) if isinstance(spec, str) else ""
    return "" if text == "*" else text

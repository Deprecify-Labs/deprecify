"""Read declared dependencies from Python manifests."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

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


def read_requirements(path: Path, root: Path) -> list[Dependency]:
    deps = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        parsed = parse_requirement(raw)
        if parsed:
            deps.append(Dependency(parsed[0], parsed[1], str(path.relative_to(root))))
    return deps


def read_pyproject(path: Path, root: Path) -> list[Dependency]:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    source = str(path.relative_to(root))
    deps: list[Dependency] = []

    project = data.get("project", {})
    requirements = list(project.get("dependencies", []))
    for group in project.get("optional-dependencies", {}).values():
        requirements.extend(group)
    for requirement in requirements:
        parsed = parse_requirement(requirement)
        if parsed:
            deps.append(Dependency(parsed[0], parsed[1], source))

    poetry = data.get("tool", {}).get("poetry", {}).get("dependencies", {})
    for name, spec in poetry.items():
        if name.lower() == "python":
            continue
        specifier = spec if isinstance(spec, str) else str(spec.get("version", ""))
        deps.append(Dependency(name, specifier, source))
    return deps


def read_manifests(root: Path, files: list[Path]) -> tuple[list[Dependency], list[str]]:
    """Collect dependencies from every manifest in `files`. Returns (deps, errors)."""
    deps: list[Dependency] = []
    errors: list[str] = []
    for path in files:
        try:
            if path.name == "pyproject.toml":
                deps.extend(read_pyproject(path, root))
            else:
                deps.extend(read_requirements(path, root))
        except (OSError, tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
            errors.append(f"{path.relative_to(root)}: {exc}")
    return deps, errors


def is_manifest(path: Path) -> bool:
    name = path.name
    return name == "pyproject.toml" or (name.startswith("requirements") and name.endswith(".txt"))

"""Which reader handles which manifest or lockfile, and reading them all."""

from __future__ import annotations

import configparser
import xml.etree.ElementTree as ElementTree
from collections.abc import Callable
from pathlib import Path

from deprecify.models import Dependency
from deprecify.scanner.manifests.gradle import (
    read_gradle,
    read_gradle_lockfile,
    read_version_catalog,
)
from deprecify.scanner.manifests.maven import read_pom
from deprecify.scanner.manifests.npm import read_package_json, read_package_lock
from deprecify.scanner.manifests.npm_locks import read_pnpm_lock, read_yarn_lock
from deprecify.scanner.manifests.pypi import read_pyproject, read_setup_cfg, read_setup_py
from deprecify.scanner.manifests.pypi_locks import read_pipfile, read_pipfile_lock, read_toml_lock
from deprecify.scanner.manifests.requirements import read_requirements
from deprecify.scanner.unread import why

_READERS: dict[str, Callable[[Path, Path], list[Dependency]]] = {
    # Python
    "pyproject.toml": read_pyproject,
    "setup.cfg": read_setup_cfg,
    "setup.py": read_setup_py,
    "Pipfile": read_pipfile,
    "uv.lock": read_toml_lock,
    "poetry.lock": read_toml_lock,
    "Pipfile.lock": read_pipfile_lock,
    # JavaScript and TypeScript
    "package.json": read_package_json,
    "package-lock.json": read_package_lock,
    "npm-shrinkwrap.json": read_package_lock,
    "yarn.lock": read_yarn_lock,
    "pnpm-lock.yaml": read_pnpm_lock,
    # Java
    "pom.xml": read_pom,
    "build.gradle": read_gradle,
    "build.gradle.kts": read_gradle,
    "gradle.lockfile": read_gradle_lockfile,
}


def _reader(path: Path) -> Callable[[Path, Path], list[Dependency]] | None:
    name = path.name
    if name in _READERS:
        return _READERS[name]
    if name.endswith(".versions.toml") and path.parent.name == "gradle":
        return read_version_catalog
    if name.endswith(".lockfile") and path.parent.name == "dependency-locks":
        return read_gradle_lockfile
    is_requirements = name.startswith("requirements") or path.parent.name == "requirements"
    if name.endswith(".txt") and is_requirements:
        return read_requirements
    return None


def is_manifest(path: Path) -> bool:
    return _reader(path) is not None


def read_manifests(root: Path, files: list[Path]) -> tuple[list[Dependency], list[str]]:
    """Collect dependencies from every manifest in `files`. Returns (deps, errors)."""
    deps: list[Dependency] = []
    errors: list[str] = []
    for path in files:
        reader = _reader(path) or read_requirements
        try:
            deps.extend(reader(path, root))
        except (
            OSError,
            UnicodeDecodeError,
            SyntaxError,
            ValueError,  # includes tomllib.TOMLDecodeError and json.JSONDecodeError
            AttributeError,  # JSON that isn't the expected shape
            configparser.Error,
            ElementTree.ParseError,
        ) as exc:
            errors.append(f"{path.relative_to(root).as_posix()}: {why(exc)}")
    return deps, errors

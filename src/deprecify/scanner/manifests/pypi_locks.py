"""Pipfile, Pipfile.lock, uv.lock and poetry.lock."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path

from deprecify.models import Dependency
from deprecify.scanner.manifests.requirements import spec_text


def read_pipfile(path: Path, root: Path) -> list[Dependency]:
    data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    source = path.relative_to(root).as_posix()
    deps = []
    for section in ("packages", "dev-packages"):
        for name, spec in data.get(section, {}).items():
            deps.append(Dependency(name, spec_text(spec), source))
    return deps


def read_toml_lock(path: Path, root: Path) -> list[Dependency]:
    """uv.lock and poetry.lock: one [[package]] table per installed package."""
    data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    source = path.relative_to(root).as_posix()
    deps = []
    for package in data.get("package", []):
        name, version = package.get("name"), package.get("version")
        if name and version:
            deps.append(Dependency(name, f"=={version}", source, locked=True))
    return deps


def read_pipfile_lock(path: Path, root: Path) -> list[Dependency]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    source = path.relative_to(root).as_posix()
    deps = []
    for section in ("default", "develop"):
        for name, info in data.get(section, {}).items():
            version = info.get("version") if isinstance(info, dict) else None
            if version:
                deps.append(Dependency(name, version, source, locked=True))
    return deps

"""package.json, package-lock.json and npm-shrinkwrap.json."""

from __future__ import annotations

import json
from pathlib import Path

from deprecify.known_apis import NPM
from deprecify.models import Dependency

_NPM_SECTIONS = ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies")


def read_package_json(path: Path, root: Path) -> list[Dependency]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    source = path.relative_to(root).as_posix()
    deps = []
    for section in _NPM_SECTIONS:
        table = data.get(section) if isinstance(data, dict) else None
        for name, spec in (table or {}).items():
            if isinstance(spec, str):
                deps.append(Dependency(name, spec, source, ecosystem=NPM))
    return deps


def read_package_lock(path: Path, root: Path) -> list[Dependency]:
    """package-lock.json and npm-shrinkwrap.json, lockfile versions 1 to 3."""
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    source = path.relative_to(root).as_posix()
    deps = []
    for key, info in (data.get("packages") or {}).items():  # v2 and v3
        name = info.get("name") if isinstance(info, dict) else None
        if "node_modules/" in key:
            name = key.rsplit("node_modules/", 1)[1]
        version = info.get("version") if isinstance(info, dict) else None
        if name and version and not info.get("link"):
            deps.append(Dependency(name, f"=={version}", source, locked=True, ecosystem=NPM))
    if deps:
        return deps
    stack = [data.get("dependencies") or {}]  # v1: nested "dependencies" tables
    while stack:
        for name, info in stack.pop().items():
            if isinstance(info, dict):
                if info.get("version"):
                    deps.append(
                        Dependency(name, f"=={info['version']}", source, locked=True, ecosystem=NPM)
                    )
                stack.append(info.get("dependencies") or {})
    return deps

"""build.gradle(.kts), version catalogs and Gradle lockfiles, read as text."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

from deprecify.known_apis import MAVEN
from deprecify.models import Dependency

# "group:artifact:version" strings, and the map form group: '...', name: '...', version: '...'
_GRADLE_STRING = re.compile(r"""["']([\w.\-]+):([\w.\-]+)(?::([^:@"'\s]+))?(?:@\w+)?["']""")
_GRADLE_MAP = re.compile(
    r"""group\s*[:=]\s*["']([^"']+)["']\s*,\s*name\s*[:=]\s*["']([^"']+)["']"""
    r"""(?:\s*,\s*version\s*[:=]\s*["']([^"']+)["'])?"""
)


def read_gradle(path: Path, root: Path) -> list[Dependency]:
    """build.gradle and build.gradle.kts, read as text: the build script is never run."""
    source = path.relative_to(root).as_posix()
    deps = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        code = line.split("//", 1)[0]
        for pattern in (_GRADLE_STRING, _GRADLE_MAP):
            for group, artifact, version in pattern.findall(code):
                deps.append(Dependency(f"{group}:{artifact}", version, source, ecosystem=MAVEN))
    return deps


def read_version_catalog(path: Path, root: Path) -> list[Dependency]:
    """gradle/libs.versions.toml: the [libraries] table, with version.ref resolved."""
    data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    source = path.relative_to(root).as_posix()
    versions = data.get("versions", {})

    def version_of(spec: object) -> str:
        if isinstance(spec, str):
            return spec
        if isinstance(spec, dict):
            if "ref" in spec:
                return version_of(versions.get(spec["ref"], ""))
            for key in ("strictly", "require", "prefer"):
                if key in spec:
                    return str(spec[key])
        return ""

    deps = []
    for library in data.get("libraries", {}).values():
        if isinstance(library, str):
            parts = library.split(":")
            if len(parts) >= 2:
                version = parts[2] if len(parts) > 2 else ""
                deps.append(Dependency(f"{parts[0]}:{parts[1]}", version, source, ecosystem=MAVEN))
            continue
        if not isinstance(library, dict):
            continue
        module = library.get("module") or (
            f"{library['group']}:{library['name']}"
            if "group" in library and "name" in library
            else ""
        )
        if module:
            deps.append(
                Dependency(module, version_of(library.get("version", "")), source, ecosystem=MAVEN)
            )
    return deps


def read_gradle_lockfile(path: Path, root: Path) -> list[Dependency]:
    """gradle.lockfile: `group:artifact:version=configurations` lines."""
    source = path.relative_to(root).as_posix()
    deps = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("empty="):
            continue
        parts = line.split("=", 1)[0].split(":")
        if len(parts) == 3:
            group, artifact, version = parts
            deps.append(
                Dependency(
                    f"{group}:{artifact}", f"=={version}", source, locked=True, ecosystem=MAVEN
                )
            )
    return deps

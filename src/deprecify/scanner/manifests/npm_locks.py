"""yarn.lock (v1 and Berry) and pnpm-lock.yaml."""

from __future__ import annotations

import re
from pathlib import Path

from deprecify.known_apis import NPM
from deprecify.models import Dependency


def _npm_name(descriptor: str) -> str:
    """`openai@^4.0.0`, `@scope/pkg@npm:^1.0.0` -> the package name."""
    descriptor = descriptor.strip().strip('"').strip("'")
    at = descriptor.find("@", 1)  # a leading @ belongs to the scope
    return descriptor[:at] if at > 0 else descriptor


def read_yarn_lock(path: Path, root: Path) -> list[Dependency]:
    """yarn.lock, both Yarn 1 and Yarn Berry (2+) formats."""
    source = path.relative_to(root).as_posix()
    deps = []
    names: list[str] = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line and not line[0].isspace() and line.rstrip().endswith(":"):
            if line.startswith(("#", "__metadata")):
                names = []
                continue
            names = [_npm_name(part) for part in line.rstrip()[:-1].split(",")]
        elif names and line.strip().startswith("version"):
            version = line.strip()[len("version") :].strip(" :\"'")
            for name in dict.fromkeys(names):
                deps.append(Dependency(name, f"=={version}", source, locked=True, ecosystem=NPM))
            names = []
    return deps


# /openai/4.20.1, /openai@4.20.1, openai@4.20.1(zod@3.22.4), '@scope/pkg@1.0.0'
_PNPM_KEY = re.compile(r"^/?((?:@[^/@]+/)?[^/@()]+)[@/](\d[^()_\s]*)")


def read_pnpm_lock(path: Path, root: Path) -> list[Dependency]:
    """pnpm-lock.yaml: the package keys under `packages:` (lockfile versions 5 to 9)."""
    source = path.relative_to(root).as_posix()
    deps = []
    in_packages = False
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line and not line[0].isspace():
            in_packages = line.rstrip() == "packages:"
            continue
        if not in_packages or not line.startswith("  ") or line.startswith("   "):
            continue
        key = line.strip().rstrip(":").strip("'\"")
        match = _PNPM_KEY.match(key)
        if match:
            name, version = match.groups()
            deps.append(Dependency(name, f"=={version}", source, locked=True, ecosystem=NPM))
    return deps

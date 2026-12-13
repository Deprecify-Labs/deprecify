"""SDK versions: which one a repository pins, and whether an entry applies to it.

Versions are compared by their numeric release parts, so `1.54.0` > `1.0` and
`1.0.0` == `1.0`. A pre-release (`1.0.0-rc1`, `2.0b1`) sorts before its release.
That covers PyPI, npm and Maven versions as they appear in lockfiles and pins.
"""

from __future__ import annotations

import re

from deprecify.known_apis import PYPI
from deprecify.models import ApiUsage, Dependency

_VERSION = re.compile(r"^v?(\d+(?:\.\d+)*)(.*)$")
_PRE = re.compile(r"^[-.]?(a|alpha|b|beta|rc|c|dev|pre|preview|m\d|snapshot)", re.IGNORECASE)
_CLAUSE = re.compile(r"^(<=|>=|==|!=|<|>)\s*(\S+)$")
_EXACT = re.compile(r"^v?\d+(?:\.\d+)*(?:[-.][\w.]+)?$")

Key = tuple[tuple[int, ...], int]


def key(version: str) -> Key | None:
    found = _VERSION.match(version.strip())
    if found is None:
        return None
    release = tuple(int(part) for part in found.group(1).split("."))
    while len(release) > 1 and release[-1] == 0:
        release = release[:-1]
    return release, 0 if _PRE.match(found.group(2)) else 1


def valid_spec(spec: str) -> bool:
    """`spec` is comma-separated clauses that must all hold, such as ">=0.27, <1.0"."""
    clauses = [_CLAUSE.match(part.strip()) for part in spec.split(",")]
    return all(c is not None and key(c.group(2)) is not None for c in clauses)


def satisfies(version: str, spec: str) -> bool:
    have = key(version)
    if have is None:
        return True  # can't tell, so the entry still applies
    for part in spec.split(","):
        found = _CLAUSE.match(part.strip())
        want = key(found.group(2)) if found else None
        if found is None or want is None:
            continue
        op = found.group(1)
        holds = {
            "<": have < want, "<=": have <= want, ">": have > want,
            ">=": have >= want, "==": have == want, "!=": have != want,
        }[op]  # fmt: skip
        if not holds:
            return False
    return True


def _exact(dep: Dependency | None) -> str | None:
    if dep is None:
        return None
    spec = dep.specifier.strip()
    if spec.startswith("=="):
        spec = spec[2:]
    elif dep.ecosystem == PYPI or not _EXACT.match(spec):
        return None  # a range such as >=1.0 or ^4.20.0 doesn't say which version is used
    return spec if key(spec) is not None else None


def pinned(usage: ApiUsage) -> tuple[str, str, str] | None:
    """(package, version, source) from the lockfile, or from an exact pin in a manifest."""
    for dep in (usage.locked, usage.declared):
        version = _exact(dep)
        if dep is not None and version is not None:
            return dep.name, version, dep.source
    return None


def status(removed_in: str, version: str) -> str:
    """What a removal means for the pinned version."""
    have, gone = key(version), key(removed_in)
    if have is not None and gone is not None and have >= gone:
        return f"removed in {removed_in}, so this code fails with the version you pin"
    return f"works with the version you pin, and breaks when you upgrade to {removed_in} or later"

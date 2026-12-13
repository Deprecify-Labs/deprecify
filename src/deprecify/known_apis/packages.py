"""Match manifest and lockfile package names to known SDKs."""

from __future__ import annotations

from deprecify.known_apis.model import PYPI, KnownApi
from deprecify.known_apis.registry import KNOWN_APIS


def normalise_package(name: str, ecosystem: str = PYPI) -> str:
    """Compare package names the way each registry does.

    PyPI follows PEP 503, so `Slack_SDK` and `slack-sdk` are equal. npm names and
    Maven coordinates are compared case-insensitively.
    """
    name = name.strip().lower()
    if ecosystem == PYPI:
        return name.replace("_", "-").replace(".", "-")
    return name


def _glob(pattern: str, name: str) -> bool:
    return name.startswith(pattern[:-1]) if pattern.endswith("*") else name == pattern


_EXACT: dict[tuple[str, str], KnownApi] = {}
_PATTERNS: list[tuple[str, str, KnownApi]] = []
for _api in KNOWN_APIS:
    for _name in (_api.package, *_api.aliases):
        _key = normalise_package(_name, _api.ecosystem)
        if _key.endswith("*"):
            _PATTERNS.append((_api.ecosystem, _key, _api))
        else:
            _EXACT.setdefault((_api.ecosystem, _key), _api)


def match_package(name: str, ecosystem: str = PYPI) -> KnownApi | None:
    """Return the known API for a package listed in a manifest or lockfile."""
    key = normalise_package(name, ecosystem)
    api = _EXACT.get((ecosystem, key))
    if api is not None:
        return api
    for pattern_ecosystem, pattern, candidate in _PATTERNS:
        if pattern_ecosystem == ecosystem and _glob(pattern, key):
            return candidate
    return None

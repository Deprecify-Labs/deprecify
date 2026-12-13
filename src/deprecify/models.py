"""Shared data types. The CLI, the GitHub Action and any hosted service all use these."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class Dependency:
    """A package declared in a manifest such as requirements.txt or pyproject.toml."""

    name: str
    specifier: str
    source: str  # manifest path, relative to the scanned root


@dataclass(frozen=True)
class CallSite:
    """One place in the code that uses a known API's SDK."""

    file: str  # relative to the scanned root
    line: int
    symbol: str  # e.g. "openai.ChatCompletion.create" or "stripe.Charge.create"


@dataclass
class ApiUsage:
    """Everything the scan found for one API provider."""

    provider: str  # e.g. "openai"
    package: str  # the PyPI package that provides the SDK
    declared: Dependency | None = None
    call_sites: list[CallSite] = field(default_factory=list)


@dataclass
class ScanReport:
    root: str
    files_scanned: int
    apis: list[ApiUsage] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

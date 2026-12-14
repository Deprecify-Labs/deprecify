"""Load the knowledge base: the files shipped with Deprecify, plus any you add."""

from __future__ import annotations

import tomllib
from collections.abc import Iterable
from importlib import resources
from pathlib import Path

from deprecify.deprecations.model import KnowledgeBase
from deprecify.deprecations.validate import KnowledgeBaseError, parse_entry


def _sources(extra: Iterable[Path]) -> list[tuple[str, str]]:
    """(name, text) of every knowledge-base file: shipped ones first, in name order."""
    shipped = resources.files("deprecify.deprecations") / "data"
    found = [
        (f"deprecations/data/{item.name}", item.read_text(encoding="utf-8"))
        for item in sorted(shipped.iterdir(), key=lambda item: item.name)
        if item.name.endswith(".toml")
    ]
    for path in extra:
        if not path.exists():
            raise KnowledgeBaseError(f"{path}: no such file or folder")
        files = sorted(path.glob("*.toml")) if path.is_dir() else [path]
        found += [(str(file), file.read_text(encoding="utf-8")) for file in files]
    return found


def load(extra: Iterable[str | Path] = ()) -> KnowledgeBase:
    """Every entry, validated. `extra` adds TOML files or folders of them.

    Raises KnowledgeBaseError naming the file and entry when anything is wrong.
    """
    entries, seen = [], {}
    for origin, text in _sources(Path(p) for p in extra):
        try:
            document = tomllib.loads(text)
        except tomllib.TOMLDecodeError as exc:
            raise KnowledgeBaseError(f"{origin}: {exc}") from exc
        unknown = set(document) - {"provider", "deprecation"}
        provider = document.get("provider")
        if unknown or not isinstance(provider, str):
            raise KnowledgeBaseError(
                f'{origin}: a file holds `provider = "..."` and [[deprecation]] tables only'
            )
        for raw in document.get("deprecation", []):
            entry = parse_entry(raw, provider, origin)
            if entry.id in seen:
                raise KnowledgeBaseError(
                    f"{origin}: id {entry.id!r} is already used in {seen[entry.id]}"
                )
            seen[entry.id] = origin
            entries.append(entry)
    kb = KnowledgeBase(entries)
    _check_chains(kb)
    return kb


def _check_chains(kb: KnowledgeBase) -> None:
    """A replacement that is retired too must lead on to one that isn't, without loops."""
    retired, mapping = kb.models, kb.replacements
    for start in mapping:
        model, steps = start, set()
        while model in retired:
            if model not in mapping or model in steps:
                entry = retired[model][0].id
                raise KnowledgeBaseError(
                    f"{entry}: {start} leads to {model}, which is retired with no single "
                    "replacement (or loops back)"
                )
            steps.add(model)
            model = mapping[model]

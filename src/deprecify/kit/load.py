"""A provider's migration kit: their deprecations, in the knowledge base's own format, and the
renames that fix them, in one TOML file their customers' Deprecify loads with --kit.

    provider = "stripe"            # one of `deprecify apis`
    [[deprecation]]                # exactly as in deprecations/data/*.toml
    id = "stripe-charges-capture-v1"
    ...
    [[rename]]
    deprecation = "stripe-charges-capture-v1"
    url = ["/v1/charges/{id}/capture", "/v2/payments/{id}/capture"]   # or call = [old, new]
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from deprecify.deprecations import Deprecation, KnowledgeBase, KnowledgeBaseError, load
from deprecify.deprecations.validate import parse_entry

NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


@dataclass
class Rename:
    deprecation: str
    kind: str  # "call" or "url"
    old: str
    new: str


@dataclass
class Kit:
    provider: str
    entries: list[Deprecation] = field(default_factory=list)
    renames: list[Rename] = field(default_factory=list)


def _rename(raw: dict, ids: set[str], where: str) -> Rename:
    kinds = [k for k in ("call", "url") if k in raw]
    pair = raw.get(kinds[0]) if len(kinds) == 1 else None
    if raw.get("deprecation") not in ids or not (isinstance(pair, list) and len(pair) == 2):
        raise KnowledgeBaseError(f"{where}: a [[rename]] names one of the kit's deprecations "
                                 "and has call = [old, new] or url = [old, new]")  # fmt: skip
    old, new = (str(p) for p in pair)
    if kinds[0] == "call" and not (NAME.match(old) and NAME.match(new)):
        raise KnowledgeBaseError(f"{where}: call renames name methods, such as create_charge")
    if kinds[0] == "url" and not (old.startswith("/") and new.startswith("/")):
        raise KnowledgeBaseError(f"{where}: url renames are paths starting with /")
    return Rename(raw["deprecation"], kinds[0], old, new)


def load_kit(path: Path) -> Kit:
    try:
        document = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise KnowledgeBaseError(f"{path}: {exc}") from exc
    if set(document) - {"provider", "deprecation", "rename"} or not isinstance(
        document.get("provider"), str
    ):
        raise KnowledgeBaseError(
            f'{path}: a kit holds provider = "...", [[deprecation]] and [[rename]]'
        )
    entries = [
        parse_entry(raw, document["provider"], str(path)) for raw in document.get("deprecation", [])
    ]
    if not entries:
        raise KnowledgeBaseError(f"{path}: a kit needs at least one [[deprecation]]")
    ids = {entry.id for entry in entries}
    renames = [
        _rename(raw, ids, f"{path}: rename {n}")
        for n, raw in enumerate(document.get("rename", []), 1)
    ]
    return Kit(document["provider"], entries, renames)


def knowledge_base(kits: list[Kit], extra=()) -> KnowledgeBase:
    """The shipped knowledge base (and any --kb files) with every kit's entries added."""
    base = load(extra)
    taken = {entry.id for entry in base.entries}
    for kit in kits:
        if clash := [e.id for e in kit.entries if e.id in taken]:
            raise KnowledgeBaseError(f"{kit.provider}'s kit reuses ids already known: {clash}")
        taken |= {e.id for e in kit.entries}
    return KnowledgeBase([*base.entries, *(e for kit in kits for e in kit.entries)])

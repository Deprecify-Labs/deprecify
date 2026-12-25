"""Check one knowledge-base entry and turn it into a `Deprecation`."""

from __future__ import annotations

import re
from typing import Any

from deprecify.deprecations.fields import (
    KnowledgeBaseError,
    read_code,
    read_date,
    read_options,
    read_replacements,
    read_strings,
    read_table,
)
from deprecify.deprecations.model import KINDS, Deprecation
from deprecify.deprecations.versions import key as version_key
from deprecify.deprecations.versions import valid_spec
from deprecify.known_apis import ECOSYSTEMS, PROVIDER_INFO

__all__ = ["KnowledgeBaseError", "parse_entry"]

_ID = re.compile(r"^[a-z0-9]+(?:[-.][a-z0-9]+)*$")
_REQUIRED = {"id", "title", "kind", "source"}
_OPTIONAL = {"provider", "replacement", "announced", "sunset", "notes", "shared_ids"}
_VERSIONED = {"removed_in", "versions"}
_MATCHERS = {"symbols", "models", "sdks", "examples", "safe", "replacements", "options"}
_TEXT = ("title", "replacement", "notes")


def parse_entry(raw: dict[str, Any], provider: str, origin: str) -> Deprecation:
    """Validate one `[[deprecation]]` table. Raises KnowledgeBaseError."""
    where = f"{origin}: {raw.get('id', '<entry without an id>')}"
    read_table(raw, _REQUIRED | _OPTIONAL | _MATCHERS | _VERSIONED, where)
    missing = _REQUIRED - set(raw)
    if missing:
        raise KnowledgeBaseError(f"{where}: missing {sorted(missing)}")
    if not isinstance(raw["id"], str) or not _ID.match(raw["id"]):
        raise KnowledgeBaseError(f"{where}: id must be lowercase words joined by '-'")
    provider = raw.get("provider", provider)
    if provider not in PROVIDER_INFO:
        raise KnowledgeBaseError(f"{where}: unknown provider {provider!r}")
    if raw["kind"] not in KINDS:
        raise KnowledgeBaseError(f"{where}: kind must be one of {sorted(KINDS)}")
    if not isinstance(raw["source"], str) or not raw["source"].startswith("https://"):
        raise KnowledgeBaseError(f"{where}: source must be an https:// link to the announcement")
    for key in _TEXT:
        if not isinstance(raw.get(key, ""), str):
            raise KnowledgeBaseError(f"{where}: {key} must be text")

    symbols = read_table(raw.get("symbols", {}), {*ECOSYSTEMS, "http"}, f"{where}: symbols")
    models = read_strings(raw["models"], f"{where}: models") if "models" in raw else ()
    sdks = read_strings(raw["sdks"], f"{where}: sdks") if "sdks" in raw else ()
    if set(sdks) - set(ECOSYSTEMS):
        raise KnowledgeBaseError(f"{where}: sdks must be among {list(ECOSYSTEMS)}")
    if not (symbols or models or sdks):
        raise KnowledgeBaseError(f"{where}: needs symbols, models or sdks to match code")
    if not isinstance(raw.get("shared_ids", False), bool) or (raw.get("shared_ids") and not models):
        raise KnowledgeBaseError(f"{where}: shared_ids is true or false, and needs models")
    removed_in = read_table(raw.get("removed_in", {}), set(ECOSYSTEMS), f"{where}: removed_in")
    versions = read_table(raw.get("versions", {}), set(ECOSYSTEMS), f"{where}: versions")
    if not all(isinstance(v, str) and version_key(v) for v in removed_in.values()):
        raise KnowledgeBaseError(f'{where}: removed_in values are versions such as "1.0.0"')
    if not all(isinstance(v, str) and valid_spec(v) for v in versions.values()):
        raise KnowledgeBaseError(f'{where}: versions values look like ">=0.27, <1.0"')
    announced = read_date(raw.get("announced"), f"{where}: announced")
    sunset = read_date(raw.get("sunset"), f"{where}: sunset")
    if announced and sunset and announced > sunset:
        raise KnowledgeBaseError(f"{where}: announced after its sunset date")

    return Deprecation(
        id=raw["id"],
        provider=provider,
        title=raw["title"],
        kind=raw["kind"],
        source=raw["source"],
        replacement=raw.get("replacement", ""),
        announced=announced,
        sunset=sunset,
        notes=raw.get("notes", ""),
        symbols={
            key: read_strings(value, f"{where}: symbols.{key}") for key, value in symbols.items()
        },
        models=models,
        sdks=sdks,
        examples=read_code(raw.get("examples", {}), f"{where}: examples"),
        shared_ids=raw.get("shared_ids", False),
        removed_in=dict(removed_in),
        versions=dict(versions),
        safe=read_code(raw.get("safe", {}), f"{where}: safe"),
        replacements=read_replacements(
            raw.get("replacements", {}), models, raw.get("replacement", ""), where
        ),
        options=read_options(raw.get("options", {}), models, raw.get("replacement", ""), where),
    )

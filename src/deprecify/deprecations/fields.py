"""Read typed fields from a knowledge-base entry, with errors that say where."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from deprecify.known_apis import ECOSYSTEMS


class KnowledgeBaseError(ValueError):
    """A knowledge-base file is malformed: the message names the file and the entry."""


def read_strings(value: Any, where: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not value:
        raise KnowledgeBaseError(f"{where}: expected a non-empty list of strings")
    if not all(isinstance(item, str) and item.strip() for item in value):
        raise KnowledgeBaseError(f"{where}: every item must be a non-empty string")
    return tuple(value)


def read_date(value: Any, where: str) -> date | None:
    if value is None:
        return None
    if not isinstance(value, date) or isinstance(value, datetime):
        raise KnowledgeBaseError(f"{where}: expected a date such as 2026-08-26")
    return value


def read_table(value: Any, keys: set[str], where: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise KnowledgeBaseError(f"{where}: expected a table")
    unknown = set(value) - keys
    if unknown:
        raise KnowledgeBaseError(f"{where}: unknown keys {sorted(unknown)}, allowed {sorted(keys)}")
    return value


def read_code(value: Any, where: str) -> dict[str, str]:
    table = read_table(value, set(ECOSYSTEMS), where)
    if not all(isinstance(code, str) and code.strip() for code in table.values()):
        raise KnowledgeBaseError(f"{where}: every example must be source code")
    return dict(table)

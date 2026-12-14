"""Compare two schemas from a client's side.

A request schema says what clients send: it breaks when it stops accepting something
it used to (a removed property or enum value, a newly required property, a narrower
type). A response schema says what clients read: it breaks when it stops providing
something (a removed property, a property that may now be missing or null).
"""

from __future__ import annotations

from typing import Any

from deprecify.openapi.model import Change
from deprecify.openapi.refs import Resolver
from deprecify.openapi.rules import RULES, quoted
from deprecify.openapi.schema_view import View, view

REQUEST, RESPONSE = "request", "response"
MAX_DEPTH = 10


def _covers(types: frozenset[str], wanted: str) -> bool:
    return wanted in types or (wanted == "integer" and "number" in types)


class SchemaDiff:
    """Collects the changes between schema pairs, for one operation."""

    def __init__(self, old: Resolver, new: Resolver, operation: str, out: list[Change]):
        self.old, self.new, self.operation, self.out = old, new, operation, out
        self.seen: set[tuple[int, int, str]] = set()

    def add(self, rule: str, where: str, **words: Any) -> None:
        level, message = RULES[rule]
        self.out.append(Change(level, rule, self.operation, where, message.format(**words)))

    def compare(self, old: Any, new: Any, side: str, where: str, depth: int = 0) -> None:
        from deprecify.openapi.schema_members import compare_members

        a, b = view(old, self.old), view(new, self.new)
        key = (id(a.node), id(b.node), side)
        if depth > MAX_DEPTH or key in self.seen:
            return
        self.seen.add(key)
        self._types(a, b, side, where)
        self._enum(a, b, side, where)
        compare_members(self, a, b, side, where, depth)
        if a.items is not None and b.items is not None:
            self.compare(a.items, b.items, side, f"{where}[]", depth + 1)

    def _types(self, a: View, b: View, side: str, where: str) -> None:
        if not a.types or not b.types:
            return
        lost = [t for t in sorted(a.types) if not _covers(b.types, t)]
        gained = [t for t in sorted(b.types) if not _covers(a.types, t)]
        now, was = ", ".join(sorted(b.types)), ", ".join(sorted(a.types))
        if side == REQUEST and lost:
            self.add("request-type-narrowed", where, types=", ".join(lost), now=now)
        if side == RESPONSE and gained:
            self.add("response-type-widened", where, types=", ".join(gained), was=was)

    def _enum(self, a: View, b: View, side: str, where: str) -> None:
        if a.enum is None or b.enum is None:
            if side == REQUEST and a.enum is None and b.enum:
                self.add("request-enum-added", where, names=quoted(b.enum))
            return
        removed = [v for v in a.enum if v not in b.enum]
        added = [v for v in b.enum if v not in a.enum]
        if side == REQUEST and removed:
            self.add("request-enum-value-removed", where, names=quoted(removed))
        if side == RESPONSE and added:
            self.add("response-enum-value-added", where, names=quoted(added))

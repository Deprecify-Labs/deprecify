"""Authentication: which security schemes an operation needs, and which exist."""

from __future__ import annotations

from deprecify.openapi.model import Change
from deprecify.openapi.rules import RULES, quoted
from deprecify.openapi.schemas import SchemaDiff

Requirements = frozenset[frozenset[str]]  # alternatives, each a set of schemes used together


def requirements(operation: dict, document: dict) -> Requirements:
    listed = operation.get("security", document.get("security"))
    if not isinstance(listed, list):
        return frozenset()
    return frozenset(frozenset(item) for item in listed if isinstance(item, dict))


def describe(alternatives: Requirements) -> str:
    if not alternatives or frozenset() in alternatives:
        return "none"
    return " or ".join(" + ".join(sorted(group)) for group in sorted(alternatives, key=sorted))


def compare_security(diff: SchemaDiff, old_doc: dict, new_doc: dict, old_op: dict, new_op: dict):
    """Breaking when a client that met an old requirement may meet no new one."""
    before, after = requirements(old_op, old_doc), requirements(new_op, new_doc)
    if before == after or not after or frozenset() in after:
        return  # unchanged, or no authentication needed any more
    clients = before or frozenset({frozenset()})  # no requirement: anyone could call it
    if any(not any(need <= has for need in after) for has in clients):
        diff.add("security-changed", "authentication", was=describe(before), now=describe(after))


def compare_schemes(old_doc: dict, new_doc: dict, out: list[Change]) -> None:
    def schemes(document: dict) -> set[str]:
        found = (document.get("components") or {}).get("securitySchemes") or {}
        return set(found) if isinstance(found, dict) else set()

    gone = sorted(schemes(old_doc) - schemes(new_doc))
    if gone:
        level, message = RULES["security-scheme-removed"]
        where = "components.securitySchemes"
        out.append(
            Change(level, "security-scheme-removed", "", where, message.format(names=quoted(gone)))
        )

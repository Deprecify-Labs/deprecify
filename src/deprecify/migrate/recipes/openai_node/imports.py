"""`import { Configuration, OpenAIApi } from "openai"` -> `import OpenAI from "openai"`, and
the same for `require`. Says which local names the v3 classes have, for the other steps."""

from __future__ import annotations

from dataclasses import dataclass, field

from tree_sitter import Node

from deprecify.migrate.recipes.openai_node.names import ROLES, TYPES
from deprecify.migrate.recipes.treeedits import Edit, descendants, replace, text

V3 = ("Configuration", "OpenAIApi")


@dataclass
class Imports:
    local: dict[str, str] = field(default_factory=dict)  # "OpenAIApi" -> its local name
    cls: str = "OpenAI"  # how this file names the new client class
    others: list[tuple[str, Node]] = field(default_factory=list)  # v3 names with no match
    added: bool = False  # the file imports OpenAI already
    edits: list[Edit] = field(default_factory=list)


def _source(node: Node) -> bool:
    return text(node).strip("'\"`") == "openai"


def _esm(statement: Node, found: Imports) -> None:
    clause = next((c for c in statement.children if c.type == "import_clause"), None)
    source = statement.child_by_field_name("source")
    if clause is None or source is None or not _source(source):
        return
    for part in clause.children:
        if part.type == "identifier":  # a default import already: import OpenAI from "openai"
            found.added, found.cls = True, text(part)
        if part.type == "namespace_import":  # import * as openai from "openai"
            ns = text(part.children[-1])
            found.local.update({name: f"{ns}.{name}" for name in V3})
            found.cls = f"{ns}.OpenAI"
        if part.type != "named_imports":
            continue
        kept = []
        for spec in (c for c in part.children if c.type == "import_specifier"):
            name = text(spec.child_by_field_name("name"))
            alias = spec.child_by_field_name("alias")
            if name in V3:
                found.local[name] = text(alias) if alias else name
            elif name not in TYPES and name != ROLES:
                kept.append(text(spec))
                found.others.append((name, spec))  # no counterpart: noted
        typed = len(kept) < sum(1 for c in part.children if c.type == "import_specifier")
        if (V3[1] in found.local or typed) and not found.added:  # one default import a file
            new = "OpenAI" + (f", {{ {', '.join(kept)} }}" if kept else "")
            found.edits.append(replace(clause, new))
            found.added = True


def _require(declarator: Node, found: Imports) -> None:
    value, pattern = declarator.child_by_field_name("value"), declarator.child_by_field_name("name")
    if value is None or pattern is None or value.type != "call_expression":
        return
    args = value.child_by_field_name("arguments")
    called = text(value.child_by_field_name("function"))
    if called != "require" or args is None or args.named_child_count != 1:
        return
    if not _source(args.named_children[0]):
        return
    if pattern.type == "identifier":  # const openai = require("openai")
        found.local.update({name: f"{text(pattern)}.{name}" for name in V3})
        found.cls = f"{text(pattern)}.OpenAI"
        return
    if pattern.type != "object_pattern":
        return
    kept = []
    for prop in pattern.named_children:
        key = prop.child_by_field_name("key") if prop.type == "pair_pattern" else prop
        value_node = prop.child_by_field_name("value") if prop.type == "pair_pattern" else prop
        if text(key) in V3:
            found.local[text(key)] = text(value_node)
        else:
            kept.append(text(prop))
    if V3[1] in found.local:
        found.edits.append(replace(pattern, "{ " + ", ".join(["OpenAI", *kept]) + " }"))
        found.added = True


def find(root: Node) -> Imports:
    found = Imports()
    for node in descendants(root):
        if node.type == "import_statement":
            _esm(node, found)
        elif node.type == "variable_declarator":
            _require(node, found)
    return found

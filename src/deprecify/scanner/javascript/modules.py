"""Across files: what each module exports that is bound to an SDK, and resolving a relative
import (`./openai`, `../lib/client.js`) to the module it names.

`export const client = new OpenAI()`, `export { client }`, `export default client`,
`module.exports = { client }`, `module.exports = client` and `exports.client = ...` are read.
Two passes let a module that re-exports another's client resolve too.
"""

from __future__ import annotations

import posixpath
from pathlib import Path

from tree_sitter import Node, Parser

from deprecify.scanner.javascript.bindings import Binding, Sdk
from deprecify.scanner.javascript.grammar import EXTENSIONS, TS, grammar_for
from deprecify.scanner.javascript.syntax import named, node_text

Exports = dict[str, Sdk]  # export name ("default"; "=" for module.exports = x) -> binding
Modules = dict[str, Exports]  # file, relative to the root -> what it exports
ORDER = (".ts", ".tsx", ".js", ".jsx", ".mts", ".mjs", ".cts", ".cjs")


def target(file: str, specifier: str, modules: Modules) -> Exports | None:
    """The exports of the module a relative specifier names, as Node and TypeScript find it."""
    if not specifier.startswith("."):
        return None
    path = posixpath.normpath(posixpath.join(posixpath.dirname(file), specifier))
    stem = path.rsplit(".", 1)[0] if path.endswith((".js", ".jsx", ".mjs", ".cjs")) else path
    for candidate in (path, *(stem + e for e in ORDER), *(f"{path}/index{e}" for e in ORDER)):
        if candidate in modules:
            return modules[candidate]
    return None


def exported(root: Node, visitor) -> Exports:
    """The module's exports bound to an SDK, evaluated in its top-level scope."""
    visitor.scopes = [visitor.module]
    found: dict[str, Binding] = {}
    value = visitor._value_binding
    for statement in named(root):
        if statement.type == "export_statement":
            declaration = statement.child_by_field_name("declaration")
            for part in named(declaration) if declaration is not None else ():
                if part.type == "variable_declarator":
                    name = node_text(part.child_by_field_name("name"))
                    found[name] = visitor.module.names.get(name)
            for clause in (c for c in named(statement) if c.type == "export_clause"):
                for spec in named(clause):
                    name, alias = (
                        spec.child_by_field_name("name"),
                        spec.child_by_field_name("alias"),
                    )
                    found[node_text(alias or name)] = visitor.module.names.get(node_text(name))
            if any(c.type == "default" for c in statement.children):
                found["default"] = value(statement.child_by_field_name("value"))
        elif statement.type == "expression_statement" and named(statement):
            _commonjs(named(statement)[0], found, value)
    return {name: binding for name, binding in found.items() if isinstance(binding, Sdk)}


def _commonjs(node: Node, found: dict[str, Binding], value) -> None:
    if node.type != "assignment_expression":
        return
    left, right = node_text(node.child_by_field_name("left")), node.child_by_field_name("right")
    if left == "module.exports" and right is not None and right.type == "object":
        for pair in named(right):
            key = pair.child_by_field_name("key") if pair.type == "pair" else pair
            found[node_text(key)] = value(pair.child_by_field_name("value") or pair)
    elif left == "module.exports":
        found["="] = found["default"] = value(right)
    elif left.startswith(("exports.", "module.exports.")):
        found[left.rsplit(".", 1)[1]] = value(right)


def project_exports(sources: list[Path], root: Path, visitor_class) -> Modules:
    """Every JavaScript module's SDK exports, in two passes for re-exports."""
    modules: Modules = {}
    files = [p for p in sources if p.suffix in EXTENSIONS]
    for _ in range(2):
        for path in files:
            try:
                text = path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeDecodeError):
                continue
            if "export" not in text:
                continue
            rel = path.relative_to(root).as_posix()
            tree = Parser(grammar_for(rel) or TS).parse(text.encode("utf-8"))
            visitor = visitor_class(rel, modules)
            visitor.run(tree.root_node)
            if found := exported(tree.root_node, visitor):
                modules[rel] = found
    return modules

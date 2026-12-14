"""Small LibCST helpers the Python recipes share."""

from __future__ import annotations

import re

import libcst as cst
from libcst.metadata import QualifiedNameProvider

_IDENTIFIER = re.compile(r"[A-Za-z_]\w*")


def dotted(node: cst.CSTNode | None) -> str | None:
    """ "a.b.c" for a chain of names; None for anything else."""
    if isinstance(node, cst.Name):
        return node.value
    if isinstance(node, cst.Attribute):
        base = dotted(node.value)
        return f"{base}.{node.attr.value}" if base else None
    return None


def expr(source: str) -> cst.BaseExpression:
    return cst.parse_expression(source)


def string(node: cst.CSTNode | None) -> str | None:
    """The text of a plain string literal, such as "content"; None for f-strings and others."""
    if isinstance(node, cst.SimpleString) and node.prefix.lower() in ("", "u"):
        return node.evaluated_value if isinstance(node.evaluated_value, str) else None
    return None


def identifier(text: str | None) -> bool:
    return bool(text) and bool(_IDENTIFIER.fullmatch(text)) and text not in ("None", "True")


def names(visitor: cst.MetadataDependent, node: cst.CSTNode) -> set[str]:
    """The qualified names a node can stand for, following imports and aliases."""
    try:
        found = visitor.get_metadata(QualifiedNameProvider, node, set())
    except KeyError:
        return set()
    return {name.name for name in found}


def module_alias(module: cst.Module, package: str) -> str | None:
    """The name `import package` (or `import package as x`) binds at the top level."""
    for statement in module.body:
        if not isinstance(statement, cst.SimpleStatementLine):
            continue
        for small in statement.body:
            if isinstance(small, cst.Import):
                for alias in small.names:
                    if dotted(alias.name) == package or (
                        alias.asname is None
                        and (dotted(alias.name) or "").startswith(package + ".")
                    ):
                        return alias.asname.name.value if alias.asname else package
    return None


def _small(statement: cst.CSTNode):
    if isinstance(statement, cst.SimpleStatementLine) and statement.body:
        return statement.body[0]
    return None


def _import_start(module: cst.Module) -> int:  # after the docstring and __future__
    at = 0
    if module.body and isinstance(_small(module.body[0]), cst.Expr):
        at = 1 if string(_small(module.body[0]).value) else 0
    while at < len(module.body) and isinstance(_small(module.body[at]), cst.ImportFrom):
        if dotted(_small(module.body[at]).module) != "__future__":
            break
        at += 1
    return at


def import_end(module: cst.Module) -> int:
    end = _import_start(module)
    for index, statement in enumerate(module.body):
        if isinstance(_small(statement), cst.Import | cst.ImportFrom):
            end = max(end, index + 1)
    return end


def add_statements(module: cst.Module, sources: list[str], at: int | None = None) -> cst.Module:
    """Insert statements after the imports, or at index `at`."""
    if not sources:
        return module
    new = [cst.parse_statement(source) for source in sources]
    at = import_end(module) if at is None else at
    return module.with_changes(body=[*module.body[:at], *new, *module.body[at:]])


def add_imports(module: cst.Module, packages: list[str]) -> cst.Module:
    """`import x` for each package not imported yet, before the other imports."""
    missing = [p for p in packages if module_alias(module, p) is None]
    return add_statements(module, [f"import {p}" for p in missing], _import_start(module))

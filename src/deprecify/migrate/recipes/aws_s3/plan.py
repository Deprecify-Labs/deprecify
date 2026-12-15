"""What the S3 recipe's steps share for one file: the edits, the ranges already replaced, the
2.x imports they need, and what they can't do (which keeps the whole file on 1.x)."""

from __future__ import annotations

from dataclasses import dataclass, field

from tree_sitter import Node

from deprecify.migrate.model import Note
from deprecify.migrate.recipes.treeedits import Edit, descendants, line, text

DECLARING = ("formal_parameter", "local_variable_declaration", "field_declaration")


@dataclass
class Plan:
    file: str
    recipe: str
    sites: dict[int, list[str]]  # line -> the symbols the scan resolved there
    local: dict[str, str] = field(default_factory=dict)  # imported 1.x class -> 2.x name
    edits: list[Edit] = field(default_factory=list)
    taken: list[tuple[int, int]] = field(default_factory=list)
    needed: set[str] = field(default_factory=set)  # 2.x imports
    notes: list[Note] = field(default_factory=list)
    failed: list[Note] = field(default_factory=list)

    def fail(self, node: Node, message: str) -> None:
        note = Note(self.file, line(node), self.recipe, message)
        self.failed += [note] * (note not in self.failed)

    def note(self, node: Node, message: str) -> None:
        self.notes.append(Note(self.file, line(node), self.recipe, message))

    def put(self, node: Node, new: str, start: int | None = None) -> None:
        begin = node.start_byte if start is None else start
        self.edits.append(Edit(begin, node.end_byte, new))
        self.taken.append((begin, node.end_byte))

    def edit(self, start: int, end: int, new: str) -> None:
        """An edit that doesn't claim the code around it (what's between stays editable)."""
        self.edits.append(Edit(start, end, new))
        self.taken.append((start, end))

    def inside(self, node: Node) -> bool:
        return any(s <= node.start_byte and node.end_byte <= e for s, e in self.taken)

    def overlaps(self, node: Node) -> bool:
        """Whether an edit touches `node`, an insertion at its very end included."""
        start, end = node.start_byte, node.end_byte
        return any((s < end and start < e) or (s == e and start <= s <= end) for s, e in self.taken)

    def resolved(self, node: Node, suffix: str) -> bool:
        """Whether the scan resolved a symbol ending in `suffix` on `node`'s line."""
        return any(symbol.endswith(suffix) for symbol in self.sites.get(line(node), ()))


def declared_type(root: Node, name: str) -> str | None:
    """The declared type of a parameter, local or field called `name` (scopes ignored)."""
    for node in descendants(root):
        if node.type not in DECLARING:
            continue
        ident = node.child_by_field_name("name")
        names = [ident] if ident is not None else [
            d.child_by_field_name("name") for d in node.children if d.type == "variable_declarator"
        ]  # fmt: skip
        if any(text(n) == name for n in names):
            return text(node.child_by_field_name("type"))
    return None


def free_name(around: Node, wanted: tuple[str, ...] = ("r", "req", "request")) -> str:
    """A lambda parameter name not used in the method around `around` (Java forbids shadowing)."""
    method = around
    while method.parent is not None and method.type not in (
        "method_declaration",
        "constructor_declaration",
        "class_body",
    ):
        method = method.parent
    used = {text(n) for n in descendants(method) if n.type == "identifier"}
    return next((name for name in wanted if name not in used), "s3Request")

"""A base for JavaScript, TypeScript and Java recipes: edits at byte ranges of a tree-sitter
tree, so everything not edited keeps its formatting and comments.

An edit never overlaps another, and a rewrite that no longer parses is not made: the file is
left as it was, with a note.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from tree_sitter import Language, Node, Parser

from deprecify.migrate.model import Note
from deprecify.migrate.recipe import Recipe


@dataclass(frozen=True)
class Edit:
    start: int  # byte offsets into the source
    end: int
    text: str


def replace(node: Node, text: str) -> Edit:
    return Edit(node.start_byte, node.end_byte, text)


def apply_edits(source: bytes, edits: list[Edit]) -> bytes:
    out, last = [], 0
    for edit in sorted(set(edits), key=lambda e: (e.start, e.end)):
        if edit.start < last:
            raise ValueError(f"overlapping edits at byte {edit.start}")
        out += [source[last : edit.start], edit.text.encode("utf-8")]
        last = edit.end
    return b"".join(out) + source[last:]


def descendants(node: Node) -> Iterator[Node]:
    """Every node under `node`, in source order (iterative: deep trees are common in JS)."""
    stack = [node]
    while stack:
        current = stack.pop()
        yield current
        stack.extend(reversed(current.children))


def text(node: Node | None) -> str:
    return node.text.decode("utf-8") if node is not None and node.text is not None else ""


def line(node: Node) -> int:
    return node.start_point[0] + 1


class TreeRecipe(Recipe):
    """Subclasses give `language(file)` and `edits(root, file, sites, kb)`."""

    def language(self, file: str) -> Language | None:
        raise NotImplementedError

    def edits(self, root: Node, file: str, sites, kb) -> tuple[list[Edit], list[Note]]:
        raise NotImplementedError

    def rewrite(self, text: str, file: str, sites, kb) -> tuple[str, list[Note]]:
        language = self.language(file)
        if language is None:
            return text, []
        tree = Parser(language).parse(text.encode("utf-8"))
        edits, notes = self.edits(tree.root_node, file, sites, kb)
        if not edits:
            return text, notes
        after = apply_edits(text.encode("utf-8"), edits)
        if Parser(language).parse(after).root_node.has_error and not tree.root_node.has_error:
            message = "Not changed: the rewrite didn't parse, so change this file by hand"
            return text, [*notes, Note(file, 1, self.id, message)]
        return after.decode("utf-8"), notes

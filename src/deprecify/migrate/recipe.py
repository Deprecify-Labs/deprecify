"""What a recipe is. A Python recipe is a LibCST transformer that keeps formatting."""

from __future__ import annotations

from collections.abc import Callable

import libcst as cst
from libcst.metadata import MetadataWrapper, PositionProvider

from deprecify.migrate.model import Note
from deprecify.models import CallSite


class Recipe:
    """Fixes the code that its knowledge-base `entries` flag.

    `requirement` is (package, version range) to set in the manifests that declare the
    package, once the recipe has changed code, such as ("openai", ">=1,<2").
    """

    id = ""
    title = ""
    entries: tuple[str, ...] = ()
    suffixes: tuple[str, ...] = (".py",)  # the files it can rewrite
    requirement: tuple[str, str] | None = None

    def matches(self, entry) -> bool:
        """Whether this recipe fixes what a knowledge-base entry flags."""
        return entry.id in self.entries

    def also(self, text: str) -> bool:
        """Whether to look at a file that no finding points to (tests that name a mock target)."""
        return False

    def rewrite(self, text: str, file: str, sites: list[CallSite], kb) -> tuple[str, list[Note]]:
        raise NotImplementedError


class Context:
    """What a transformer needs besides the tree: where nodes are, and a place for notes."""

    def __init__(self, recipe: str, file: str, wrapper: MetadataWrapper, kb, sites, state) -> None:
        self.recipe, self.file, self.kb, self.sites = recipe, file, kb, sites
        self.state: dict = state  # shared by the transformers of one recipe on one file
        self.positions = wrapper.resolve(PositionProvider)
        self.notes: list[Note] = []

    def line(self, node: cst.CSTNode) -> int:
        position = self.positions.get(node)
        return position.start.line if position else 0

    def note(self, node: cst.CSTNode, message: str) -> None:
        self.note_line(self.line(node), message)

    def note_line(self, line: int, message: str) -> None:
        self.notes.append(Note(self.file, line, self.recipe, message))


class PythonRecipe(Recipe):
    """A recipe that rewrites Python with LibCST transformers, run one after another."""

    def wants(self, text: str) -> bool:
        """A quick test that the file can contain what this recipe changes."""
        return True

    def transformers(self) -> list[Callable[[Context], cst.CSTTransformer]]:
        raise NotImplementedError

    def rewrite(self, text: str, file: str, sites: list[CallSite], kb) -> tuple[str, list[Note]]:
        if not self.wants(text):
            return text, []
        try:
            module = cst.parse_module(text)
        except cst.ParserSyntaxError as exc:
            return text, [Note(file, exc.raw_line, self.id, "Not changed: can't parse this file")]
        notes: list[Note] = []
        state: dict = {}
        for make in self.transformers():
            wrapper = MetadataWrapper(module)
            context = Context(self.id, file, wrapper, kb, sites, state)
            module = wrapper.visit(make(context))
            notes += context.notes
        return module.code, notes

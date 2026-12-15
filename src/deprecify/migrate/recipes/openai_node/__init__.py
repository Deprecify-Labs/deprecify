"""openai (Node) v3 -> the current client: imports, the client, method calls, response bodies,
errors and the v3 types that have a counterpart. Tests that mock v3's classes are noted."""

from __future__ import annotations

import re

from deprecify.migrate.model import Note
from deprecify.migrate.recipes.openai_node import calls, clients, imports, responses
from deprecify.migrate.recipes.openai_node import names as n
from deprecify.migrate.recipes.treeedits import TreeRecipe, descendants, line, replace, text
from deprecify.scanner.javascript.grammar import EXTENSIONS, grammar_for

MOCKS = re.compile(r"\b(?:jest|vi)\.(?:mock|spyOn)\b[\s\S]*\b(?:Configuration|OpenAIApi)\b")
V3_TYPES = re.compile(r"\b(?:" + "|".join([*n.TYPES, n.ROLES]) + r")\b[\s\S]*['\"]openai['\"]")
ROLES = {
    "System": '"system"',
    "User": '"user"',
    "Assistant": '"assistant"',
    "Function": '"function"',
}


class OpenAINodeV4(TreeRecipe):
    id = "openai-node-v4"
    title = "openai (Node) v3 to the current client: OpenAI, method paths, response bodies"
    entries = ("openai-node-v4-configuration-api",)
    suffixes = tuple(sorted(EXTENSIONS))
    requirement = ("openai", "^6.0.0")
    requirement_note = n.VERSION_NOTE

    def language(self, file):
        return grammar_for(file)

    def also(self, text: str) -> bool:
        return bool(MOCKS.search(text) or V3_TYPES.search(text))  # mocks; files of v3 types

    def edits(self, root, file, sites, kb):
        found = imports.find(root)
        made, notes = clients.rewrite(root, found, file, self.id)
        if any(note.message.startswith("Not changed") for note in notes):
            return [], [*notes, Note(file, 1, self.id, n.WHOLE_NOTE)]
        changed_edits, call_notes, changed = calls.rewrite(root, sites, file, self.id)
        cls = found.cls if found.added or "." in found.cls else None
        body_edits, body_notes = responses.rewrite(root, changed, cls, file, self.id)
        edits = [*found.edits, *made, *changed_edits, *body_edits, *self._types(root, found)]
        notes += call_notes + body_notes
        if found.added:  # a v3 file: say what has no counterpart
            notes += [Note(file, line(spec), self.id, n.TYPE_NOTE.format(name=name))
                      for name, spec in found.others]  # fmt: skip
        if MOCKS.search(text(root)):
            notes.append(Note(file, 1, self.id, n.MOCK_NOTE))
        return edits, notes

    def _types(self, root, found):
        """v3 type names -> their OpenAI.* counterpart, and the role enum -> strings."""
        if not found.added:
            return []
        out = []
        for node in descendants(root):
            if node.type == "type_identifier" and text(node) in n.TYPES:
                out.append(replace(node, n.TYPES[text(node)]))
            elif (
                node.type == "member_expression"
                and text(node.child_by_field_name("object")) == n.ROLES
            ):
                role = text(node.child_by_field_name("property"))
                if role in ROLES:
                    out.append(replace(node, ROLES[role]))
        return out

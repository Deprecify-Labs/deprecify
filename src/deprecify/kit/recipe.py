"""A kit's renames as a recipe: on each line the scan tied to one of the kit's deprecations,
`create_charge(` becomes `create_payment(`, and "/v1/charges/{id}/capture" becomes
"/v2/payments/{id}/capture" (whatever the code puts where {id} is). Any language: it edits
lines, like the model-ids recipe. A flagged line no rename fits is left, with a note.
"""

from __future__ import annotations

import re

from deprecify.kit.load import Kit, Rename
from deprecify.migrate.model import Note
from deprecify.migrate.recipe import Recipe

PARAM = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")
SEGMENT = r"[^/?#\"'`\s]+"  # what code puts in a path parameter: 42, {cid}, ${id}, " + id + "


def _url_pattern(old: str) -> re.Pattern:
    parts, last = [], 0
    for match in PARAM.finditer(old):
        parts += [re.escape(old[last : match.start()]), f"(?P<{match.group(1)}>{SEGMENT})"]
        last = match.end()
    return re.compile("".join([*parts, re.escape(old[last:])]) + r"(?![\w-])")


def apply(rename: Rename, line: str) -> str:
    if rename.kind == "call":
        return re.sub(rf"(?<![\w$]){re.escape(rename.old)}(?=\s*\()", rename.new, line)
    return _url_pattern(rename.old).sub(
        lambda m: PARAM.sub(lambda p: m.groupdict().get(p.group(1), p.group(0)), rename.new), line
    )


class KitRecipe(Recipe):
    id = "provider-kit"
    title = "A provider's migration kit (--kit): its renames"
    suffixes = ("",)  # code in any language

    def __init__(self, kits: list[Kit]) -> None:
        self.entries = tuple(e.id for kit in kits for e in kit.entries)
        self.sources = {e.id: e.source for kit in kits for e in kit.entries}
        self.renames = [r for kit in kits for r in kit.renames]

    def matches(self, entry) -> bool:
        return entry.id in self.entries

    def rewrite(self, text, file, sites, kb):
        lines, notes = text.splitlines(keepends=True), []
        for number in sorted({s.line for s in sites if 0 < s.line <= len(lines)}):
            before = lines[number - 1]
            for rename in self.renames:
                after = apply(rename, lines[number - 1])
                if after != lines[number - 1]:
                    lines[number - 1] = after
                    what = f"{rename.old} -> {rename.new}"
                    notes.append(
                        Note(file, number, self.id, f"{what}: {self.sources[rename.deprecation]}")
                    )
            if lines[number - 1] == before:
                notes.append(
                    Note(file, number, self.id, "Not changed: no rename in the kit fits this line")
                )
        return "".join(lines), notes

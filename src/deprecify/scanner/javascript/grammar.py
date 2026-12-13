"""tree-sitter grammars for each JavaScript and TypeScript file extension."""

from __future__ import annotations

import tree_sitter_javascript
import tree_sitter_typescript
from tree_sitter import Language

JS = Language(tree_sitter_javascript.language())
TS = Language(tree_sitter_typescript.language_typescript())
TSX = Language(tree_sitter_typescript.language_tsx())
GRAMMARS = {
    ".js": JS,
    ".jsx": JS,
    ".mjs": JS,
    ".cjs": JS,
    ".ts": TS,
    ".mts": TS,
    ".cts": TS,
    ".tsx": TSX,
}
EXTENSIONS = frozenset(GRAMMARS)


def grammar_for(file: str) -> Language | None:
    for extension, language in GRAMMARS.items():
        if file.endswith(extension):
            return language
    return None

"""Read what each call site sends, parsing each file once."""

from __future__ import annotations

import ast
from pathlib import Path

from tree_sitter import Parser

from deprecify.links.js_fields import js_sent
from deprecify.links.python_fields import python_sent
from deprecify.links.sent import UNKNOWN, Sent
from deprecify.models import CallSite
from deprecify.scanner.javascript.constants import HTTP_FUNCTIONS
from deprecify.scanner.javascript.grammar import grammar_for
from deprecify.scanner.python.syntax import HTTP_VERBS


class SentReader:
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self._trees: dict[str, object] = {}

    def _tree(self, file: str):
        if file not in self._trees:
            tree = None
            try:
                source = (self.root / file).read_bytes()
                if file.endswith(".py"):
                    tree = ast.parse(source)
                elif (grammar := grammar_for(file)) is not None:
                    tree = Parser(grammar).parse(source).root_node
            except (OSError, SyntaxError, ValueError, RecursionError):
                tree = None
            self._trees[file] = tree
        return self._trees[file]

    def sent(self, site: CallSite) -> Sent:
        """What the call at `site` sends; UNKNOWN for Java or code that can't be read."""
        tree = self._tree(site.file)
        if tree is None:
            return UNKNOWN
        http = site.kind == "http"
        if isinstance(tree, ast.AST):
            names = HTTP_VERBS | {"request"} if http else {site.symbol.rsplit(".", 1)[-1]}
            for name in sorted(names):
                found = python_sent(tree, site.line, name, http)
                if found is not UNKNOWN:
                    return found
            return UNKNOWN
        names = HTTP_FUNCTIONS if http else {site.symbol.rsplit(".", 1)[-1]}
        for name in sorted(names):
            found = js_sent(tree, site.line, name, http)
            if found is not UNKNOWN:
                return found
        return UNKNOWN

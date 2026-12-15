"""Layer 1: state, name lookup, recording, and dispatch to `_visit_<node type>`.

Each layer only calls methods from the layers below it. `visit` is the one
exception: it finds handlers by name and sends classes to `_class`.
"""

from __future__ import annotations

from tree_sitter import Node

from deprecify.known_apis import KnownApi, match_java
from deprecify.models import CallSite
from deprecify.scanner.java.bindings import Binding, Scope, Sdk
from deprecify.scanner.java.constants import CLASS_LIKE
from deprecify.scanner.java.own import Methods
from deprecify.scanner.java.syntax import named


class Base:
    def __init__(
        self,
        file: str,
        own_classes: frozenset[str] = frozenset(),
        own_types: frozenset[str] = frozenset(),
        methods=None,
    ) -> None:
        self.file, self.methods = file, methods or Methods()  # the project's own methods
        self.own_classes = own_classes  # full names of classes the repository declares
        self.own_types = own_types  # their simple names
        self.imported: set[str] = set()  # every simple name imported, SDK or not
        self.wildcards: list[tuple[KnownApi, str]] = []  # import com.stripe.model.*;
        self.ambiguous = False  # a non-SDK, non-JDK wildcard import: don't guess names
        self.lambda_params: dict[int, list[Binding]] = {}  # lambda node id -> its parameters
        self.scopes: list[Scope] = [Scope("file")]
        self.types: dict[str, Sdk] = {}  # simple class name -> imported SDK class
        self.static_imports: dict[str, Sdk] = {}  # import static com.stripe.Stripe.apiKey
        self.sites: list[tuple[KnownApi, CallSite]] = []

    def _match(self, name: str) -> KnownApi | None:
        """The SDK a Java name belongs to, unless it names a class the repository declares.

        The LangChain4j examples put their own classes in `dev.langchain4j.example`,
        inside the SDK's namespace. Only declared classes are excluded, not whole
        packages: a stray `package com.twilio;` must not hide every Twilio import.
        """
        parts = name.split(".")
        for end in range(len(parts), 1, -1):
            if ".".join(parts[:end]) in self.own_classes:
                return None
        return match_java(name)

    def _add(self, api: KnownApi, node: Node, symbol: str, kind: str) -> None:
        self.sites.append((api, CallSite(self.file, node.start_point.row + 1, symbol, kind)))

    def _lookup(self, name: str) -> tuple[bool, Binding]:
        """(found, binding) for a local variable, parameter or field."""
        for scope in reversed(self.scopes):
            if name in scope.names:
                return True, scope.names[name]
        return False, None

    def _field(self, name: str) -> Binding:
        """`this.name`: a field of the innermost class."""
        for scope in reversed(self.scopes):
            if scope.kind == "class":
                return scope.names.get(name)
        return None

    def visit(self, node: Node | None) -> None:
        if node is None:
            return
        kind = node.type
        if kind in ("import_declaration", "package_declaration", "line_comment", "block_comment"):
            return
        if kind in CLASS_LIKE:
            self._class(node)
            return
        handler = getattr(self, f"_visit_{kind}", None)
        if handler is not None:
            handler(node)
        else:
            for child in named(node):
                self.visit(child)

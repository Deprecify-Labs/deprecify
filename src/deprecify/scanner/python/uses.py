"""Layer 7: record calls, references and raw HTTP calls. This is the full visitor."""

from __future__ import annotations

import ast

from deprecify.known_apis import PYPI, api_for, match_url
from deprecify.scanner.python.statements import Statements
from deprecify.scanner.python.syntax import HTTP_VERBS, URL_FUNCTIONS, URL_KEYWORDS, dotted


class Visitor(Statements):
    def visit_Call(self, node: ast.Call) -> None:
        resolved = self._resolve(node.func)
        if resolved:
            self._add(resolved.api, node.lineno, resolved.symbol, "call")
        else:
            self._record_http(node)
        self._inner.add(id(node.func))
        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> None:
        """Static references such as `openai.types.Completion` or `stripe.api_version`.

        Attribute reads on client objects (`client.chat`) are left out: they are
        the start of a call, which is recorded on its own.
        """
        if isinstance(node.value, ast.Attribute):
            self._inner.add(id(node.value))
        if id(node) not in self._inner and isinstance(node.ctx, ast.Load):
            resolved = self._resolve(node)
            if resolved is not None and "()" not in resolved.symbol:
                self._add(resolved.api, node.lineno, resolved.symbol, "reference")
                return
        self.generic_visit(node)

    def _record_http(self, node: ast.Call) -> None:
        """requests.get("https://api.openai.com/v1/models") and friends."""
        name = dotted(node.func)
        verb = name[-1].removesuffix("()") if name else ""
        keywords = {k.arg: k.value for k in node.keywords if k.arg in URL_KEYWORDS}
        if verb.lower() not in HTTP_VERBS and verb not in URL_FUNCTIONS and not keywords:
            return
        candidates = list(keywords.values())
        method = verb.upper() if verb.lower() in HTTP_VERBS else "HTTP"
        if verb.lower() == "request" and len(node.args) >= 2:  # requests.request("POST", url)
            method = (self._static_string(node.args[0]) or "HTTP").upper()
            candidates.insert(0, node.args[1])
        elif node.args:
            candidates.insert(0, node.args[0])
        for expr in candidates:
            url = self._static_string(expr)
            provider = match_url(url) if url else None
            if provider is not None:
                api = api_for(provider, PYPI)
                self._add(api, node.lineno, f"{method} {url.split('?')[0]}", "http")
                return

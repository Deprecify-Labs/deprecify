"""Layer 10: raw HTTP calls such as fetch(), axios and new URL()."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.known_apis import NPM, api_for, match_url
from deprecify.scanner.javascript.constants import (
    HTTP_FUNCTIONS,
    HTTP_VERBS,
    URL_KEYS,
)
from deprecify.scanner.javascript.definitions import Definitions
from deprecify.scanner.javascript.syntax import (
    named,
    node_text,
    property_name,
    string_value,
)


class Http(Definitions):
    def _record_http(self, node: Node, function: Node | None, args: Node | None) -> None:
        """fetch("https://api.openai.com/v1/models"), axios.post(url), new URL(path, base)."""
        if function is None:
            return
        name = property_name(function) if function.type != "identifier" else node_text(function)
        if name not in HTTP_FUNCTIONS:
            return
        arguments = named(args)
        method = name.upper() if name in HTTP_VERBS else ("GET" if name == "fetch" else "HTTP")
        candidates: list[Node] = arguments[:1]
        for arg in arguments:
            if arg.type != "object":
                continue
            for pair in named(arg):
                if pair.type != "pair":
                    continue
                key = pair.child_by_field_name("key")
                key_name = (
                    string_value(key)
                    if key is not None and key.type == "string"
                    else node_text(key)
                )
                value = pair.child_by_field_name("value")
                if key_name in URL_KEYS and value is not None:
                    candidates.append(value)
                elif key_name == "method":
                    method = (self._static_string(value) or method).upper()
        if name == "URL" and len(arguments) >= 2:  # new URL("/v1/models", BASE)
            path, base = self._static_string(arguments[0]), self._static_string(arguments[1])
            if base and path is not None and not path.startswith(("http:", "https:")):
                provider = match_url(base)
                if provider is not None:
                    url = base.rstrip("/") + "/" + path.lstrip("/")
                    self._add(api_for(provider, NPM), node, f"{method} {url}", "http")
                    return
        for expr in candidates:
            url = self._static_string(expr)
            provider = match_url(url) if url else None
            if provider is not None:
                symbol = f"{method} {url.split('?')[0]}"
                self._add(api_for(provider, NPM), node, symbol, "http")
                return

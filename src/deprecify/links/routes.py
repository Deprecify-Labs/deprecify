"""The operations two versions of a spec describe, in a form call sites can be matched to."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from deprecify.known_apis import match_url
from deprecify.openapi.operations import METHODS

VERSION = re.compile(r"v\d+(?:alpha\d*|beta\d*)?")  # /v1/, /v2beta/: not a resource name
_PARAM = re.compile(r"{[^}]+}")
_WORD = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+")


def singular(word: str) -> str:
    """Good enough to make "customers" and "Customer" meet. Both sides go through it."""
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith(("sses", "ches", "shes", "xes")):
        return word[:-2]
    if word.endswith("s") and not word.endswith("ss") and len(word) > 3:
        return word[:-1]
    return word


def split(name: str) -> list[str]:
    """ "PaymentIntent", "payment_intents" and "payment-intents" -> ["payment", "intent"]."""
    return [singular(word.lower()) for word in _WORD.findall(name)]


@dataclass(frozen=True)
class Route:
    key: str  # "POST /v1/customers/{}": the method and path shape, the same in both versions
    method: str
    pattern: re.Pattern[str]
    words: str  # the path's literal segments run together: "paymentintentconfirm"
    item: bool  # the path ends with a parameter, as /v1/customers/{customer} does
    literals: int  # literal segments: the more, the more specific the match


@dataclass
class Routes:
    routes: list[Route] = field(default_factory=list)
    bases: list[tuple[str, str]] = field(default_factory=list)  # (host, path) of each server
    vocabulary: set[str] = field(default_factory=set)  # every word in a literal segment
    provider: str | None = None  # the known API the servers point at


def _route(method: str, path: str) -> Route:
    segments = [s for s in path.strip("/").split("/") if s]
    literal = [s for s in segments if not _PARAM.search(s) and not VERSION.fullmatch(s)]
    regex = "".join("/" + ("[^/]+" if _PARAM.search(s) else re.escape(s)) for s in segments)
    shape = _PARAM.sub("{}", path)
    return Route(
        key=f"{method} {shape}",
        method=method,
        pattern=re.compile(f"{regex or '/'}/?"),
        words="".join(w for s in literal for w in split(s)),
        item=bool(segments) and bool(_PARAM.search(segments[-1])),
        literals=len([s for s in segments if not _PARAM.search(s)]),
    )


def build(*documents: dict) -> Routes:
    """Every operation in any of the documents, and the servers they are served from."""
    found = Routes()
    keys: set[str] = set()
    for document in documents:
        for path, item in (document.get("paths") or {}).items():
            for method in METHODS:
                if not isinstance(item, dict) or not isinstance(item.get(method), dict):
                    continue
                route = _route(method.upper(), str(path))
                if route.key not in keys:
                    keys.add(route.key)
                    found.routes.append(route)
                    found.vocabulary.update(split(re.sub(_PARAM, "", str(path))))
        for server in document.get("servers") or []:
            url = str(server.get("url", "")) if isinstance(server, dict) else ""
            parts = urlsplit(url)
            host = "" if "{" in parts.netloc else (parts.hostname or "")
            base = (host, "" if "{" in parts.path else parts.path.rstrip("/"))
            if url and base not in found.bases:
                found.bases.append(base)
            found.provider = found.provider or (match_url(url) if host else None)
    return found

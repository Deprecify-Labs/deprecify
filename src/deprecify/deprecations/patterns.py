"""Match call-site symbols and URLs against knowledge-base patterns.

A symbol pattern names a path in the scanner's own notation, such as
`openai.ChatCompletion` or `com.amazonaws`. `*` stands for any text inside one
dotted part (`openai.*.beta.assistants` matches `openai.OpenAI().beta.assistants`)
and `**` for any text at all. A pattern matches a symbol that equals it or
continues it with `.`, `/`, `(` or `[`, so `files.upload` never matches
`files.uploadV2`.
"""

from __future__ import annotations

import re
from functools import cache

from deprecify.models import CallSite

_IMPORT_FROM = re.compile(r"^from (\S+) import (\S+)$")


@cache
def compile_symbol(pattern: str) -> re.Pattern[str]:
    parts = (re.escape(part).replace(r"\*", "[^.]*") for part in pattern.split("**"))
    return re.compile(".*".join(parts) + r"(?=$|[./(\[])")


def site_symbol(site: CallSite) -> str:
    """The dotted name a call site stands for, with import statements turned into names.

    `from openai import ChatCompletion` -> `openai.ChatCompletion`; `import "openai"` ->
    `openai`; `import static a.B.c` -> `a.B.c`; `new openai.OpenAIApi` -> `openai.OpenAIApi`.
    """
    symbol = site.symbol.removeprefix("new ")
    if site.kind != "import":
        return symbol
    found = _IMPORT_FROM.match(symbol)
    if found:
        return f"{found.group(1)}.{found.group(2)}".removesuffix(".*")
    for prefix in ("import static ", "import ", "export from ", "require(", "import("):
        if symbol.startswith(prefix):
            symbol = symbol[len(prefix) :]
            break
    return symbol.strip('"()').removesuffix(".*")


def matches_symbol(pattern: str, symbol: str) -> bool:
    return compile_symbol(pattern).match(symbol) is not None


def matches_url(pattern: str, url: str) -> bool:
    """`https://api.openai.com/v1/assistants` matches itself, sub-paths and query strings."""
    return url.startswith(pattern) and url[len(pattern) : len(pattern) + 1] in ("", "/", "?")

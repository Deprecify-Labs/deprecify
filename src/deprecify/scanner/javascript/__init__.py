"""Find where JavaScript and TypeScript code uses known APIs, using tree-sitter.

Resolves:
  * imports:          import OpenAI from "openai" / import { S3Client } from "@aws-sdk/client-s3"
                      import * as AWS from "aws-sdk" / import Stripe = require("stripe")
                      const { OpenAI } = require("openai") / await import("openai")
                      export { toFile } from "openai"
  * client variables: const client = new OpenAI(); await client.chat.completions.create(...)
  * class members:    this.client = new OpenAI() in any method, class fields, and
                      constructor(private stripe: Stripe) parameter properties
  * type annotations: function handler(client: OpenAI) / let client: OpenAI | null
  * references:       err instanceof Stripe.errors.StripeCardError / class X extends OpenAI
  * raw HTTP calls:   fetch("https://api.openai.com/v1/models"), axios.post(`${BASE}/charges`)

A default import, a namespace import and require() all stand for the package
itself, so `new OpenAI()` after `import OpenAI from "openai"` is recorded as
`new openai`, and calls on the client as `openai().chat.completions.create`.
A call chain such as `Foo.builder().a().b()` is recorded once, as a whole.

Function bodies are read after the code around them, as in the Python scanner.
The code is parsed, never run, and anything that can't be resolved is skipped.
"""

from __future__ import annotations

from tree_sitter import Parser

from deprecify.known_apis import KnownApi
from deprecify.models import CallSite
from deprecify.scanner.javascript.grammar import TS, grammar_for
from deprecify.scanner.javascript.modules import project_exports
from deprecify.scanner.javascript.uses import Visitor

__all__ = ["project_modules", "scan_source"]


def scan_source(
    source: str, file: str, modules: dict | None = None
) -> list[tuple[KnownApi, CallSite]]:
    """Return (api, call site) pairs for one JavaScript or TypeScript file, in line order.

    tree-sitter recovers from syntax errors, so a broken file still gives what can be read.
    """
    language = grammar_for(file) or TS
    tree = Parser(language).parse(source.encode("utf-8"))
    return Visitor(file, modules).run(tree.root_node)


def project_modules(sources, root) -> dict:
    """The SDK objects each of the project's modules exports, for imports across files."""
    return project_exports(list(sources), root, Visitor)

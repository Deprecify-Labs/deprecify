"""Find where Java code uses known APIs, using tree-sitter.

Resolves:
  * imports:          import com.stripe.model.Charge; import static com.stripe.Stripe.apiKey;
  * static calls:     Charge.create(params) / ChatCompletionCreateParams.builder()...build()
  * typed names:      OpenAIClient client = ...; client.chat().completions().create(params)
                      fields, parameters, var, records, for-each, try-with-resources, lambdas
  * fully qualified:  com.stripe.Stripe.apiKey = "..."
  * references:       ChatModel.GPT_4O / catch (StripeException e) / Charge::retrieve
  * raw HTTP calls:   URI.create("https://api.stripe.com/v1/charges"), new HttpPost(url),
                      restTemplate.postForObject(BASE + "/v1/charges", ...)

Java declares types, so a variable's declared type says what it is. Symbols use
the full class name, and `()` marks an instance or a call result:
`com.openai.client.OpenAIClient().chat().completions().create`. A call chain such
as `Params.builder().model(m).build()` is recorded once, as a whole.

Wildcard imports (`import com.stripe.model.*;`) are recorded, but the classes
they bring in are not resolved: that would need the SDK's class list.
"""

from __future__ import annotations

import tree_sitter_java
from tree_sitter import Language, Parser

from deprecify.known_apis import KnownApi
from deprecify.models import CallSite
from deprecify.scanner.java import own
from deprecify.scanner.java.project import project_classes
from deprecify.scanner.java.syntax import declared_package, declared_types
from deprecify.scanner.java.uses import Visitor

__all__ = [
    "declared_package",
    "declared_types",
    "project_classes",
    "project_methods",
    "scan_source",
]

JAVA = Language(tree_sitter_java.language())
EXTENSIONS = frozenset({".java"})


def scan_source(
    source: str,
    file: str,
    own_classes: frozenset[str] = frozenset(),
    own_types: frozenset[str] = frozenset(),
    methods=None,
) -> list[tuple[KnownApi, CallSite]]:
    """Return (api, call site) pairs for one Java file, in line order.

    `own_classes` (full names) and `own_types` (simple names) are the classes the
    scanned repository declares: they are the project's own code, never an SDK.
    tree-sitter recovers from syntax errors, so a broken file still gives what can be read.
    """
    tree = Parser(JAVA).parse(source.encode("utf-8"))
    return Visitor(file, own_classes, own_types, methods).run(tree.root_node)


def project_methods(sources, root):
    """The project's own methods that return SDK objects (see own.py)."""
    return own.project_methods(list(sources), root, JAVA)

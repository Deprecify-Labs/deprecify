"""Find where Python code uses known APIs, by walking the syntax tree.

Resolves:
  * imports:            import stripe / import openai as oa / from stripe import Charge
                        from google import genai / from google.cloud import storage
  * direct calls:       stripe.Charge.create(...)
  * client variables:   client = OpenAI(); client.chat.completions.create(...)
  * other bindings:     client: OpenAI = ...  /  with Client() as c  /  (c := Client())
                        def handler(client: OpenAI)  /  self.client = OpenAI() in any method
  * references:         openai.api_key = ...  /  except stripe.error.CardError
  * raw HTTP calls:     requests.post("https://api.stripe.com/v1/charges")
                        httpx.Client(base_url=f"{BASE}/v1"), with BASE a string constant

Names are tracked per module, class and function scope. Function bodies are
read after the code around them, the way Python looks names up when a function
runs. A name rebound to something unknown stops counting as an SDK object.
The code is parsed, never imported or run, and anything that can't be
resolved is skipped rather than guessed.
"""

from __future__ import annotations

import ast

from deprecify.known_apis import KnownApi
from deprecify.models import CallSite
from deprecify.scanner.python.uses import Visitor

__all__ = ["scan_source"]


def scan_source(source: str, file: str) -> list[tuple[KnownApi, CallSite]]:
    """Return (api, call site) pairs for one Python file, in line order. Raises SyntaxError."""
    tree = ast.parse(source, filename=file)
    return Visitor(file).run(tree)

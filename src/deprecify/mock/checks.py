"""What a request to the mock is missing: required query parameters and required top-level
fields of a JSON body, as its OpenAPI operation declares them. A real API would answer 400.

Standard library only: this runs inside the test sandbox next to server.py.
"""

from __future__ import annotations

import json

try:
    from synth import resolve  # run as a file inside the sandbox
except ImportError:
    from deprecify.mock.synth import resolve


def _parameters(item: dict, operation: dict, document: dict) -> list[dict]:
    found = {}
    for raw in [*(item.get("parameters") or []), *(operation.get("parameters") or [])]:
        parameter = resolve(raw, document)
        if isinstance(parameter, dict) and parameter.get("name"):
            found[(parameter.get("in"), parameter["name"])] = parameter  # the operation's wins
    return list(found.values())


def _body_schema(operation: dict, document: dict) -> tuple[bool, dict]:
    body = resolve(operation.get("requestBody") or {}, document)
    content = body.get("content") or {} if isinstance(body, dict) else {}
    media = next((v for k, v in content.items() if "json" in k), None)
    schema = resolve((media or {}).get("schema") or {}, document)
    return bool(body.get("required")), schema if isinstance(schema, dict) else {}


def missing(item: dict, operation: dict, document: dict, query: dict, raw_body: bytes) -> list[str]:
    """What the request leaves out, such as "query parameter 'limit'" or "body field 'model'"."""
    gaps = [
        f"query parameter '{p['name']}'"
        for p in _parameters(item, operation, document)
        if p.get("in") == "query" and p.get("required") and p["name"] not in query
    ]
    required, schema = _body_schema(operation, document)
    try:
        body = json.loads(raw_body) if raw_body else None
    except ValueError:
        body = None
    if body is None:
        return gaps + (["a JSON body"] if required and schema else [])
    if isinstance(body, dict):
        gaps += [f"body field '{f}'" for f in _required(schema, document) if f not in body]
    return gaps


def _required(schema: dict, document: dict, depth: int = 0) -> list[str]:
    """Required fields, including those an `allOf` part declares (as OpenAI's spec does)."""
    found = list(schema.get("required") or [])
    for part in schema.get("allOf") or [] if depth < 4 else []:
        part = resolve(part, document)
        if isinstance(part, dict):
            found += [f for f in _required(part, document, depth + 1) if f not in found]
    return found

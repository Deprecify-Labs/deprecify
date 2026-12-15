"""An example value for a JSON Schema, from an OpenAPI document: the schema's own example
where it has one, otherwise the simplest value of the right shape.

Standard library only: the mock server runs inside the test sandbox, where only Python is.
"""

from __future__ import annotations

FORMATS = {
    "date-time": "2026-01-01T00:00:00Z",
    "date": "2026-01-01",
    "uri": "https://example.com",
    "url": "https://example.com",
    "email": "user@example.com",
    "uuid": "00000000-0000-0000-0000-000000000000",
}
SCALARS = {"integer": 0, "number": 0.0, "boolean": False, "null": None}
DEPTH = 8  # deep or looping schemas stop here


def resolve(node, document: dict):
    """Follow local $refs ("#/components/schemas/X")."""
    seen = set()
    while isinstance(node, dict) and isinstance(node.get("$ref"), str) and node["$ref"] not in seen:
        seen.add(node["$ref"])
        target = document
        for part in node["$ref"].lstrip("#/").split("/"):
            part = part.replace("~1", "/").replace("~0", "~")
            target = target.get(part, {}) if isinstance(target, dict) else {}
        node = target
    return node


def example(schema, document: dict, depth: int = 0):
    schema = resolve(schema, document)
    if not isinstance(schema, dict) or depth > DEPTH:
        return None
    for key in ("example", "default", "const"):
        if key in schema:
            return schema[key]
    if isinstance(schema.get("examples"), list) and schema["examples"]:
        return schema["examples"][0]
    if isinstance(schema.get("enum"), list) and schema["enum"]:
        return schema["enum"][0]
    if "allOf" in schema:
        merged: dict = {}
        for part in schema["allOf"]:
            value = example(part, document, depth + 1)
            if isinstance(value, dict):
                merged.update(value)
        return merged
    for key in ("oneOf", "anyOf"):
        if isinstance(schema.get(key), list) and schema[key]:
            return example(schema[key][0], document, depth + 1)
    kind = schema.get("type")
    if isinstance(kind, list):  # OpenAPI 3.1: ["string", "null"]
        kind = next((k for k in kind if k != "null"), "null")
    if kind == "object" or (kind is None and "properties" in schema):
        props = schema.get("properties") or {}
        return {name: example(sub, document, depth + 1) for name, sub in props.items()}
    if kind == "array":
        return [example(schema.get("items", {}), document, depth + 1)]
    if kind == "string":
        return FORMATS.get(schema.get("format", ""), "string")
    return SCALARS.get(kind)


def response(operation: dict, document: dict) -> tuple[int, object]:
    """The status and body a mock answers with: the first success response's example."""
    responses = operation.get("responses") or {}
    codes = sorted(str(code) for code in responses if str(code).startswith("2")) or ["200"]
    found = resolve(responses.get(codes[0]) or responses.get(int(codes[0])) or {}, document)
    content = found.get("content", {}) if isinstance(found, dict) else {}
    media = content.get("application/json") or next(iter(content.values()), {})
    if isinstance(media, dict) and "example" in media:
        return int(codes[0]), media["example"]
    return int(codes[0]), example(
        media.get("schema", {}) if isinstance(media, dict) else {}, document
    )

"""Every rule `deprecify diff` applies: its level and how it is described."""

from deprecify.openapi.model import BREAKING, DEPRECATION, SAFE

# rule: (level, message). Messages may use {names}, {types}, {was}, {now}, {variant}.
RULES = {
    "operation-removed": (BREAKING, "Removed: calls to it will fail."),
    "deprecated-operation-removed": (BREAKING, "Removed, after being marked deprecated."),
    "operation-added": (SAFE, "Added."),
    "operation-deprecated": (DEPRECATION, "Marked deprecated."),
    "parameter-removed": (BREAKING, "Removed: requests that still send it may be rejected."),
    "required-parameter-added": (BREAKING, "New and required: existing requests don't send it."),
    "parameter-added": (SAFE, "Added (optional)."),
    "parameter-now-required": (BREAKING, "Now required."),
    "parameter-deprecated": (DEPRECATION, "Marked deprecated."),
    "request-body-now-required": (BREAKING, "A request body is now required."),
    "request-media-type-removed": (BREAKING, "No longer accepts {names}."),
    "success-response-removed": (BREAKING, "Status {names} is no longer returned."),
    "response-media-type-removed": (BREAKING, "No longer returns {names}."),
    "security-changed": (BREAKING, "Authentication changed: was {was}, now {now}."),
    "security-scheme-removed": (BREAKING, "Security scheme {names} was removed."),
    "request-type-narrowed": (BREAKING, "No longer accepts {types}: now {now}."),
    "response-type-widened": (BREAKING, "Can now be {types} (was {was})."),
    "request-enum-added": (BREAKING, "Now only accepts {names}."),
    "request-enum-value-removed": (BREAKING, "No longer accepts {names}."),
    "response-enum-value-added": (SAFE, "Can now return {names}."),
    "request-property-removed": (BREAKING, "Removed: requests that still send it may be rejected."),
    "response-property-removed": (BREAKING, "Removed from responses: code that reads it breaks."),
    "required-property-added": (BREAKING, "New and required: existing requests don't send it."),
    "request-property-added": (SAFE, "Added (optional)."),
    "response-property-added": (SAFE, "Added."),
    "property-now-required": (BREAKING, "Now required."),
    "response-property-now-optional": (BREAKING, "No longer always present in the response."),
    "property-deprecated": (DEPRECATION, "Marked deprecated."),
    "request-variant-removed": (BREAKING, "No longer accepts the {variant} variant."),
    "response-variant-added": (SAFE, "Can now return the {variant} variant."),
}  # fmt: skip


def quoted(values) -> str:
    """`a`, `b` and 3 more."""
    values = [f"`{v}`" for v in values]
    more = f" and {len(values) - 6} more" if len(values) > 6 else ""
    return ", ".join(values[:6]) + more

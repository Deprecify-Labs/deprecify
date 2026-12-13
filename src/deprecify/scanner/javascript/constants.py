"""Names the JavaScript scanner treats specially."""

from __future__ import annotations

HTTP_VERBS = {"get", "post", "put", "patch", "delete", "head", "options"}
HTTP_FUNCTIONS = HTTP_VERBS | {
    "fetch",
    "request",
    "axios",
    "got",
    "ky",
    "ofetch",
    "$fetch",
    "create",  # axios.create({ baseURL })
    "URL",
    "Request",
}
URL_KEYS = {"url", "baseURL", "baseUrl", "prefixUrl", "uri"}
PROMISE_METHODS = {"then", "catch", "finally"}
# Properties every JavaScript error or object has: not part of an SDK's API.
BUILTIN_MEMBERS = {"name", "message", "stack", "cause", "constructor"}
# Expressions that wrap another without changing what it refers to.
WRAPPERS = {
    "parenthesized_expression",
    "non_null_expression",
    "as_expression",
    "satisfies_expression",
    "type_assertion",
    "await_expression",
}
FUNCTIONS = {
    "function_declaration",
    "generator_function_declaration",
    "function_expression",
    "function",
    "generator_function",
    "arrow_function",
}
CLASSES = {"class_declaration", "abstract_class_declaration", "class"}
TYPE_ONLY = {"ambient_declaration", "comment"}
TYPE_DECLARATIONS = {"interface_declaration", "type_alias_declaration"}

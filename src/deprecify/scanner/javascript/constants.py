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
# Array and string methods: plain JavaScript on a field an SDK object holds (`choices.map`).
# Not on a call's result, where an SDK can name its own methods so (`query.filter()`).
VALUE_METHODS = {
    "map", "filter", "forEach", "reduce", "find", "findIndex", "findLast", "some", "every",
    "includes", "indexOf", "join", "slice", "flat", "flatMap", "concat", "sort", "at", "push",
    "split", "trim", "toLowerCase", "toUpperCase", "startsWith", "endsWith", "replace",
}  # fmt: skip
# fetch's Response and web streams, anywhere. Not text() or json(): SDKs have those too.
BODY_METHODS = {"arrayBuffer", "blob", "formData", "pipeThrough", "pipeTo", "getReader"}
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

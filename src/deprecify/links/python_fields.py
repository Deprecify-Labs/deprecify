"""The fields a Python call sends: keyword arguments, and dicts written out in the call."""

from __future__ import annotations

import ast

from deprecify.links.sent import UNKNOWN, Sent

# Keyword arguments that set how a request is made rather than what it sends.
OPTIONS = {
    "extra_headers", "extra_query", "timeout", "api_key", "stripe_account", "stripe_version",
    "idempotency_key", "max_network_retries", "headers", "auth", "verify", "cookies",
    "allow_redirects", "proxies", "cert", "follow_redirects",
}  # fmt: skip
MERGED = {"extra_body", "params"}  # dicts whose keys are fields of the request itself
BODY = {"json", "data", "params", "content"}  # what requests and httpx send


def walk(node: ast.AST, prefix: str, sent: Sent) -> None:
    """Record the field paths a literal value spells out."""
    if isinstance(node, ast.Dict):
        for key, value in zip(node.keys, node.values, strict=True):
            if isinstance(key, ast.Constant) and isinstance(key.value, str):
                path = f"{prefix}.{key.value}" if prefix else key.value
                sent.paths.add(path)
                walk(value, path, sent)
            else:
                sent.open.add(prefix)  # **other or a computed key
    elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "dict":
        for keyword in node.keywords:
            if keyword.arg is None:
                sent.open.add(prefix)
                continue
            path = f"{prefix}.{keyword.arg}" if prefix else keyword.arg
            sent.paths.add(path)
            walk(keyword.value, path, sent)
    elif isinstance(node, ast.List | ast.Tuple):
        for item in node.elts:
            walk(item.value if isinstance(item, ast.Starred) else item, f"{prefix}[]", sent)
            if isinstance(item, ast.Starred):
                sent.open.add(f"{prefix}[]")
    elif isinstance(node, ast.Constant | ast.JoinedStr | ast.UnaryOp):
        sent.scalars.add(prefix)
    else:
        sent.open.add(prefix)  # a variable or a call: what it holds isn't known here


def _name(func: ast.AST) -> str:
    return func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")


def python_sent(tree: ast.AST, line: int, method: str, http: bool) -> Sent:
    """What the call to `method` on `line` sends. UNKNOWN when it isn't there."""
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and node.lineno == line and _name(node.func) == method
    ]
    if not calls:
        return UNKNOWN
    call, sent = calls[0], Sent()
    if http and len(call.args) >= 2 and method != "request":
        walk(call.args[1], "", sent)  # requests.post(url, data)
    written = any(isinstance(a, ast.Dict) for a in call.args) or any(
        k.arg not in OPTIONS for k in call.keywords
    )
    for argument in call.args if not http else ():
        if isinstance(argument, ast.Dict):
            walk(argument, "", sent)  # client.customers.create({"email": ...})
        elif not isinstance(argument, ast.Constant) and not written:
            sent.open.add("")  # the whole request in a variable, or only an ID: can't tell
    for keyword in call.keywords:
        if keyword.arg is None:
            sent.open.add("")
        elif http:
            if keyword.arg in BODY:
                walk(keyword.value, "", sent)
        elif keyword.arg in MERGED:
            walk(keyword.value, "", sent)
        elif keyword.arg not in OPTIONS:
            sent.paths.add(keyword.arg)
            walk(keyword.value, keyword.arg, sent)
    return sent

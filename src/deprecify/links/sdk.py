"""Which operation an SDK call uses, from the names generated SDKs share with the paths.

`client.chat.completions.create` is POST /chat/completions, `stripe.Customer.retrieve`
is GET /v1/customers/{customer}, and `PaymentIntent.confirm` is POST .../confirm. A call
is linked only when exactly one operation fits.
"""

from __future__ import annotations

from deprecify.links.routes import VERSION, Route, Routes, split
from deprecify.models import CallSite

UPDATE = ("POST", "PATCH", "PUT")  # the order to prefer when a path has more than one
# Namespaces in SDKs that aren't part of the path: client.beta.chat.completions.create.
NAMESPACES = {"beta", "resources", "with_raw_response", "with_streaming_response"}
# SDK helpers that send the same request as `create`, then poll, stream or parse it.
CREATE = ("create", "parse", "stream", "create_and_poll", "createAndPoll", "upload_and_poll")
VERBS = {
    **{name.lower(): (("POST",), False) for name in CREATE},
    "list": (("GET",), False),
    "retrieve": (("GET",), True),
    "get": (("GET",), True),
    "update": (UPDATE, True),
    "modify": (UPDATE, True),
    "delete": (("DELETE",), True),
    "del": (("DELETE",), True),
}


def method_parts(symbol: str) -> list[str]:
    """ "openai.OpenAI().chat.completions.create" -> ["chat", "completions", "create"]."""
    tail = symbol.rsplit("().", 1)[1] if "()." in symbol else symbol.partition(".")[2]
    return [
        p
        for p in tail.split(".")
        if p and "(" not in p and not VERSION.fullmatch(p) and p not in NAMESPACES
    ]


def calls_api(site: CallSite) -> bool:
    """Whether a site may call an operation: a method on a resource, not a constructor such
    as `OpenAI()` or a type such as `openai.types.chat.ChatCompletion`."""
    if site.kind == "http":
        return True
    names = site.symbol.split(".")
    if "types" in names or any(name.startswith("_") for name in names):
        return False  # openai.types.chat.ChatCompletion.model_validate, openai._models...
    parts = method_parts(site.symbol)
    return site.kind == "call" and len(parts) >= 2 and parts[-1][:1].islower()


def sdk_route(site: CallSite, routes: Routes) -> Route | None:
    parts = method_parts(site.symbol)
    if len(parts) < 2:
        return None
    *names, verb = parts
    names = [n for n in names if split(n) and set(split(n)) <= routes.vocabulary]
    target = "".join(w for n in names for w in split(n))
    if not target:
        return None
    if verb.lower() in VERBS:
        methods, item = VERBS[verb.lower()]
        found = [r for r in routes.routes if r.words == target and r.item == item]
        found = [r for m in methods for r in found if r.method == m][:1]
    else:
        action = target + "".join(split(verb))
        found = [r for r in routes.routes if r.words == action and not r.item]
    return found[0] if len(found) == 1 else None

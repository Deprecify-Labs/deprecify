"""Check that `deprecify diff --code` links real SDK and HTTP calls to the right operations.

    uv run python benchmarks/spec_links.py --workdir /tmp/deprecify-links

Repositories from corpus.toml, at their pinned commits, are matched against pinned
versions of OpenAI's and Stripe's published specs (both MIT licensed). Each case lists
calls that must link to a given operation, and calls that must not link at all, such as
webhook helpers and endpoints the API no longer has. Exits 1 if any expectation fails.
The cloned code is only parsed, never imported or run.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

from run import fetch  # benchmarks/run.py: a shallow checkout of one pinned commit

from deprecify.links.match import route_of
from deprecify.links.routes import build
from deprecify.links.sdk import calls_api
from deprecify.openapi import load_spec
from deprecify.scanner import scan

SPECS = {
    "openai": "https://raw.githubusercontent.com/openai/openai-openapi/"
    "05379f5cbe83431fea1321e587f3e37b40ca9d2d/openapi.json",
    "stripe": "https://raw.githubusercontent.com/stripe/openapi/"
    "dd85ea1200a89962401b128b60fe461e690b2d83/openapi/spec3.json",
}
STRIPE_HELPERS = {"stripe().webhooks.constructEvent", "stripe.Webhook.construct_event"}
CASES = [
    ("stripe-samples/accept-a-payment", "a435916227b8faec2f9f6d5069844d03c4531852", [],
     "stripe", {
         "stripe().paymentIntents.create": "POST /v1/payment_intents",
         "stripe.PaymentIntent.create": "POST /v1/payment_intents",
         "com.stripe.model.PaymentIntent.create": "POST /v1/payment_intents",
         "stripe().checkout.sessions.retrieve": "GET /v1/checkout/sessions/{}",
         "stripe.tax.Calculation.create": "POST /v1/tax/calculations",
     }, STRIPE_HELPERS | {"com.stripe.Stripe.setAppInfo"}),
    ("stripe-samples/subscription-use-cases", "fb6e9d4a01bcbaea17eb3ad686e0e97e79f1def2", [],
     "stripe", {
         "com.stripe.model.Subscription.retrieve": "GET /v1/subscriptions/{}",
         "stripe.Subscription.modify": "POST /v1/subscriptions/{}",
         "stripe().subscriptions.update": "POST /v1/subscriptions/{}",
         "stripe().customers.create": "POST /v1/customers",
     }, STRIPE_HELPERS | {"stripe.Invoice.upcoming"}),  # Stripe has removed upcoming
    ("openai/openai-node", "c407729b6b24a1752ff38ab63407c4bd5703be7d", ["examples"],
     "openai", {
         "openai().models.list": "GET /models",
         "openai().chat.completions.create": "POST /chat/completions",
         "openai().beta.responses.create": "POST /responses",
         "openai.OpenAI().responses.parse": "POST /responses",
         "openai().chat.completions.stream": "POST /chat/completions",
         "openai().images.edit": "POST /images/edits",
     }, {"openai().chat.completions.runTools", "openai().webhooks.verifySignature"}),
    ("openai/openai-agents-python", "f997fdc44f9a99b6c41d5b75ea59620100144c58", [],
     "openai", {
         "openai.AsyncOpenAI().conversations.items.list": "GET /conversations/{}/items",
         "openai.AsyncOpenAI().audio.transcriptions.create": "POST /audio/transcriptions",
         "openai.AsyncOpenAI().vector_stores.files.create_and_poll": "POST /vector_stores/{}/files",
         "POST https://api.openai.com/v1/responses": "POST /responses",
     }, {"openai.AsyncOpenAI().webhooks.unwrap",
         "openai.types.chat.ChatCompletion.model_validate"}),
]  # fmt: skip


def check(repo: Path, provider: str, routes, must: dict, never: set) -> tuple[int, int, list]:
    found: dict[str, set] = defaultdict(set)
    for usage in scan(repo).apis:
        if usage.provider != provider:
            continue
        for site in usage.call_sites:
            if calls_api(site):
                route = route_of(site, routes)
                found[site.symbol].add(route.key if route else None)
    problems = [
        f"{symbol}: expected {key}, got {sorted(map(str, found.get(symbol, {'nothing'})))}"
        for symbol, key in must.items()
        if found.get(symbol) != {key}
    ]
    problems += [f"{s}: should not link" for s in never if found.get(s, {None}) != {None}]
    linked = sum(1 for keys in found.values() if keys != {None})
    return linked, len(found), problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--workdir", type=Path, required=True, help="Where to clone repos.")
    workdir = parser.parse_args().workdir
    routes = {provider: build(load_spec(url)) for provider, url in SPECS.items()}
    failed = 0
    for name, commit, paths, provider, must, never in CASES:
        dest = workdir / name.replace("/", "__")
        fetch(name, commit, paths, dest)
        linked, total, problems = check(dest, provider, routes[provider], must, never)
        failed += bool(problems)
        print(f"{'FAIL' if problems else 'ok  '}  {name}: {linked} of {total} methods linked")
        for problem in problems:
            print(f"      {problem}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

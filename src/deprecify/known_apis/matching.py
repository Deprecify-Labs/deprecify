"""Match imports, Java names and URLs to known SDKs and providers."""

from __future__ import annotations

from deprecify.known_apis.model import MAVEN, NPM, PYPI, KnownApi
from deprecify.known_apis.registry import BASE_URLS, KNOWN_APIS


def _longest(candidates: list[KnownApi]) -> KnownApi | None:
    return max(candidates, key=lambda api: len(api.import_name), default=None)


def match_import(module: str) -> KnownApi | None:
    """Return the known API for a Python module path, e.g. `stripe.checkout`."""
    return _longest(
        [
            api
            for api in KNOWN_APIS
            if api.ecosystem == PYPI
            and (module == api.import_name or module.startswith(api.import_name + "."))
        ]
    )


def match_npm_import(specifier: str) -> KnownApi | None:
    """Return the known API for a JavaScript import path, e.g. `openai/resources`."""
    found = []
    for api in KNOWN_APIS:
        if api.ecosystem != NPM:
            continue
        name = api.import_name
        if name.endswith("*"):
            if specifier.startswith(name[:-1]):
                found.append(api)
        elif specifier == name or specifier.startswith(name + "/"):
            found.append(api)
    return _longest(found)


def match_java(name: str) -> KnownApi | None:
    """Return the known API for a Java package or class name, e.g. `com.stripe.model.Charge`."""
    return _longest(
        [
            api
            for api in KNOWN_APIS
            if api.ecosystem == MAVEN
            and (name == api.import_name or name.startswith(api.import_name + "."))
        ]
    )


def api_for(provider: str, ecosystem: str) -> KnownApi:
    """The registry entry for a provider in an ecosystem (used for raw HTTP calls).

    A provider with no SDK in that ecosystem gets an entry with no package.
    """
    for api in KNOWN_APIS:
        if api.provider == provider and api.ecosystem == ecosystem:
            return api
    return KnownApi(provider, "", "", ecosystem)


def match_url(url: str) -> str | None:
    """Return the provider whose base URL `url` starts with.

    The character after the base URL must end the host or path segment, so
    `https://api.stripe.com.example.org` does not count as Stripe.
    """
    lowered = url.strip().lower()
    for provider, bases in BASE_URLS.items():
        for base in bases:
            if lowered.startswith(base) and lowered[len(base) : len(base) + 1] in (
                "",
                "/",
                "?",
                ":",
            ):
                return provider
    return None

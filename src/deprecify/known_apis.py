"""Registry of API SDKs that Deprecify recognises.

Each entry maps an import name (what code writes after `import`) to the API
provider and the PyPI package that ships it. Adding an API is a one-line change:
open a pull request.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class KnownApi:
    provider: str
    package: str
    import_name: str


KNOWN_APIS: tuple[KnownApi, ...] = (
    KnownApi(provider="openai", package="openai", import_name="openai"),
    KnownApi(provider="stripe", package="stripe", import_name="stripe"),
    KnownApi(provider="twilio", package="twilio", import_name="twilio"),
    KnownApi(provider="sendgrid", package="sendgrid", import_name="sendgrid"),
    KnownApi(provider="slack", package="slack-sdk", import_name="slack_sdk"),
    KnownApi(provider="github", package="PyGithub", import_name="github"),
    KnownApi(provider="google-genai", package="google-genai", import_name="google.genai"),
    KnownApi(provider="mistral", package="mistralai", import_name="mistralai"),
    KnownApi(provider="cohere", package="cohere", import_name="cohere"),
    KnownApi(provider="shopify", package="ShopifyAPI", import_name="shopify"),
)


def normalise_package(name: str) -> str:
    """PEP 503 normalisation, so `Slack_SDK` and `slack-sdk` compare equal."""
    return name.strip().lower().replace("_", "-").replace(".", "-")


BY_PACKAGE: dict[str, KnownApi] = {normalise_package(api.package): api for api in KNOWN_APIS}


def match_import(module: str) -> KnownApi | None:
    """Return the known API for an imported module path, e.g. `stripe.checkout`."""
    for api in KNOWN_APIS:
        if module == api.import_name or module.startswith(api.import_name + "."):
            return api
    return None

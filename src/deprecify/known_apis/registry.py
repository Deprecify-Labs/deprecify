"""Every provider and SDK package, gathered from the category modules."""

from __future__ import annotations

from deprecify.known_apis import (
    ai_media,
    ai_models,
    ai_tools,
    business,
    cloud,
    devtools,
    messaging,
    payments,
    web,
)
from deprecify.known_apis.model import KnownApi, Provider

_MODULES = (ai_models, ai_media, ai_tools, payments, messaging, devtools, business, web, cloud)

KNOWN_APIS: tuple[KnownApi, ...] = tuple(api for module in _MODULES for api in module.APIS)
PROVIDER_INFO: dict[str, Provider] = {p.name: p for m in _MODULES for p in m.PROVIDERS}
PROVIDERS: tuple[str, ...] = tuple(PROVIDER_INFO)

# Where each provider's API lives, so `requests.post(...)`, `fetch(...)` or
# `URI.create(...)` calls to it are found even without the SDK.
BASE_URLS: dict[str, tuple[str, ...]] = {
    p.name: p.base_urls for p in PROVIDER_INFO.values() if p.base_urls
}

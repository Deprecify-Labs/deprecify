"""The API registry is consistent, and the source code keeps to its own layout rules."""

from pathlib import Path

from deprecify.known_apis import (
    CATEGORIES,
    KNOWN_APIS,
    PROVIDER_INFO,
    match_import,
    match_java,
    match_npm_import,
    match_package,
    match_url,
)
from deprecify.scanner import scan

SOURCE = Path(__file__).parent.parent / "src" / "deprecify"


def test_every_sdk_has_a_provider_with_a_known_category():
    assert {api.provider for api in KNOWN_APIS} <= set(PROVIDER_INFO)
    assert {p.category for p in PROVIDER_INFO.values()} <= set(CATEGORIES)
    assert len(PROVIDER_INFO) >= 100


def test_urls_are_https_and_packages_are_unique():
    for provider in PROVIDER_INFO.values():
        for url in (*provider.base_urls, provider.changelog):
            assert not url or (url.startswith("https://") and not url.endswith(" ")), provider.name
    seen = set()
    for api in KNOWN_APIS:
        key = (api.ecosystem, api.package, api.import_name)
        assert key not in seen, key
        seen.add(key)


def test_new_providers_match_in_every_ecosystem():
    assert match_import("qdrant_client.models").provider == "qdrant"
    assert match_import("vertexai.generative_models").provider == "google-vertex-ai"
    assert match_npm_import("@ai-sdk/openai").provider == "vercel-ai-sdk"
    assert match_npm_import("@slack/web-api").provider == "slack"
    assert match_java("com.braintreegateway.BraintreeGateway").provider == "braintree"
    assert match_java("com.auth0.jwt.JWT") is None  # a JWT library, not the Auth0 API
    assert match_package("llama-index-core").provider == "llamaindex"
    assert match_url("https://api.x.ai/v1/chat/completions") == "xai"
    assert match_url("https://api.x.com/2/tweets") == "x-twitter"


def test_scan_reports_http_calls_to_new_providers(tmp_path: Path):
    (tmp_path / "a.py").write_text(
        'import requests\nrequests.post("https://api.deepseek.com/chat")\n', encoding="utf-8"
    )
    report = scan(tmp_path)
    assert [(u.provider, u.call_sites[0].symbol) for u in report.apis] == [
        ("deepseek", "POST https://api.deepseek.com/chat")
    ]


def test_every_source_file_is_at_most_100_lines():
    long = {
        str(path.relative_to(SOURCE)): count
        for path in SOURCE.rglob("*.py")
        if (count := len(path.read_text(encoding="utf-8").splitlines())) > 100
    }
    assert long == {}, "split these files: keep each Python module under 100 lines"

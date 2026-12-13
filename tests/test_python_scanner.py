from deprecify.scanner.python import scan_source


def symbols(source: str) -> list[tuple[str, str]]:
    return [(api.provider, site.symbol) for api, site in scan_source(source, "app.py")]


def calls(source: str) -> list[tuple[str, str]]:
    """Like symbols(), without the import lines."""
    return [
        (api.provider, site.symbol)
        for api, site in scan_source(source, "app.py")
        if site.kind != "import"
    ]


def test_plain_import_and_call():
    found = symbols("import stripe\nstripe.Charge.create(amount=100)\n")
    assert ("stripe", "import stripe") in found
    assert ("stripe", "stripe.Charge.create") in found


def test_import_alias():
    found = symbols("import openai as oa\noa.Completion.create(prompt='hi')\n")
    assert ("openai", "openai.Completion.create") in found


def test_from_import():
    found = symbols("from stripe import Customer\nCustomer.retrieve('cus_1')\n")
    assert ("stripe", "stripe.Customer.retrieve") in found


def test_client_variable_is_followed():
    source = (
        "from openai import OpenAI\n"
        "client = OpenAI()\n"
        "client.chat.completions.create(model='m', messages=[])\n"
    )
    found = symbols(source)
    assert ("openai", "openai.OpenAI().chat.completions.create") in found


def test_submodule_import():
    # `from google import genai` is the documented way to import the Google Gen AI SDK
    found = symbols("from google import genai\ngenai.Client().models.list()\n")
    assert ("google-genai", "from google import genai") in found
    assert ("google-genai", "google.genai.Client().models.list") in found
    found = symbols("import google.genai\ngoogle.genai.Client()\n")
    assert ("google-genai", "google.genai.Client") in found


def test_from_import_of_a_submodule_sdk():
    found = symbols("from google.cloud import storage\nstorage.Client().bucket('b')\n")
    assert ("google-cloud-storage", "google.cloud.storage.Client().bucket") in found


def test_namespace_import_only_claims_its_own_submodule():
    source = (
        "import google.genai\nimport google.auth\ngoogle.auth.default()\ngoogle.genai.Client()\n"
    )
    assert calls(source) == [("google-genai", "google.genai.Client")]


def test_client_stored_on_self_is_followed_in_every_method():
    source = (
        "from openai import OpenAI\n"
        "class Assistant:\n"
        "    def ask(self, q):\n"  # defined before __init__ on purpose
        "        return self.client.chat.completions.create(model='m', messages=[])\n"
        "    def __init__(self):\n"
        "        self.client = OpenAI()\n"
    )
    assert ("openai", "openai.OpenAI().chat.completions.create") in calls(source)


def test_dataclass_field_annotation():
    source = (
        "from dataclasses import dataclass\nimport stripe\n"
        "@dataclass\nclass Billing:\n    client: stripe.StripeClient\n"
        "    def charge(self):\n        return self.client.charges.create()\n"
    )
    assert ("stripe", "stripe.StripeClient().charges.create") in calls(source)


def test_annotated_assignment_and_parameter_annotations():
    source = (
        "from typing import Optional\nfrom openai import OpenAI\n"
        "client: OpenAI = OpenAI()\nclient.responses.create(model='m')\n"
        "def handler(c: Optional[OpenAI]):\n    c.models.list()\n"
        "def other(c: 'OpenAI | None'):\n    c.files.list()\n"
    )
    found = calls(source)
    assert ("openai", "openai.OpenAI().responses.create") in found
    assert ("openai", "openai.OpenAI().models.list") in found
    assert ("openai", "openai.OpenAI().files.list") in found


def test_with_and_async_with():
    source = (
        "import anthropic\n"
        "async def run():\n"
        "    async with anthropic.AsyncAnthropic() as c:\n"
        "        await c.messages.create(model='m', max_tokens=1, messages=[])\n"
    )
    assert ("anthropic", "anthropic.AsyncAnthropic().messages.create") in calls(source)


def test_walrus_and_tuple_assignment():
    source = (
        "import stripe\nfrom openai import OpenAI\n"
        "if (sc := stripe.StripeClient('k')):\n    sc.customers.create()\n"
        "a, b = OpenAI(), stripe.StripeClient('k')\na.models.list()\n"
    )
    found = calls(source)
    assert ("stripe", "stripe.StripeClient().customers.create") in found
    assert ("openai", "openai.OpenAI().models.list") in found


def test_reassignment_stops_tracking_but_none_placeholder_does_not():
    rebound = "from openai import OpenAI\nclient = OpenAI()\nclient = object()\nclient.foo()\n"
    assert ("openai", "openai.OpenAI().foo") not in calls(rebound)
    placeholder = (
        "from openai import OpenAI\nclient = OpenAI()\nclient = None\nclient.models.list()\n"
    )
    assert ("openai", "openai.OpenAI().models.list") in calls(placeholder)


def test_unannotated_parameter_hides_module_client():
    source = "from openai import OpenAI\nclient = OpenAI()\ndef f(client):\n    client.foo()\n"
    assert ("openai", "openai.OpenAI().foo") not in calls(source)


def test_function_bodies_see_names_defined_later():
    source = (
        "def ask():\n    return client.chat.completions.create()\n"
        "from openai import OpenAI\nclient = OpenAI()\n"
    )
    assert ("openai", "openai.OpenAI().chat.completions.create") in calls(source)


def test_references_to_sdk_attributes_and_exceptions():
    source = (
        "import openai\nopenai.api_key = 'k'\n"
        "try:\n    openai.ChatCompletion.create()\n"
        "except openai.error.RateLimitError:\n    pass\n"
    )
    found = [(s.kind, s.symbol) for _, s in scan_source(source, "app.py")]
    assert ("reference", "openai.api_key") in found
    assert ("reference", "openai.error.RateLimitError") in found
    assert ("call", "openai.ChatCompletion.create") in found


def test_raw_http_calls_to_known_api_urls():
    source = (
        "import requests, httpx\n"
        "BASE = 'https://api.stripe.com/v1'\n"
        "requests.post(f'{BASE}/charges?expand=x', data={})\n"
        "requests.request('DELETE', 'https://api.openai.com/v1/files/1')\n"
        "httpx.Client(base_url='https://api.anthropic.com')\n"
        "logger.info('https://api.openai.com')\n"
        "requests.get('https://api.stripe.com.example.org/x')\n"
        "requests.get('https://example.com/api')\n"
    )
    found = [(api.provider, s.symbol) for api, s in scan_source(source, "app.py")]
    assert found == [
        ("stripe", "POST https://api.stripe.com/v1/charges"),
        ("openai", "DELETE https://api.openai.com/v1/files/1"),
        ("anthropic", "HTTP https://api.anthropic.com"),
    ]


def test_url_built_from_self_attribute():
    source = (
        "import httpx\nclass GitHub:\n"
        "    def __init__(self):\n        self.base = 'https://api.github.com'\n"
        "    def repos(self):\n        return httpx.get(self.base + '/user/repos')\n"
    )
    assert calls(source) == [("github", "GET https://api.github.com/user/repos")]


def test_new_registry_entries():
    for module, provider in [
        ("anthropic", "anthropic"),
        ("boto3", "aws"),
        ("google.generativeai", "google-generativeai"),
        ("hubspot", "hubspot"),
        ("huggingface_hub", "huggingface"),
        ("langchain_openai", "langchain-openai"),
        ("pinecone", "pinecone"),
        ("resend", "resend"),
    ]:
        assert symbols(f"import {module}\n") == [(provider, f"import {module}")]


def test_unknown_libraries_are_ignored():
    assert symbols("import requests\nrequests.get('https://example.com')\n") == []


def test_line_numbers():
    sites = scan_source("\n\nimport stripe\n", "app.py")
    assert sites[0][1].line == 3


def test_relative_imports_are_ignored():
    assert symbols("from .stripe import helper\n") == []


def test_dunder_attributes_are_not_sdk_uses():
    """Found by the benchmark: `error.__cause__ = ...` was recorded as an SDK reference."""
    src = "import openai\nerr = openai.APIError('x')\nerr.__cause__ = None\nerr.body = None\n"
    assert [s for _, s in calls(src)] == ["openai.APIError", "openai.APIError().body"]


def test_static_references_in_any_expression():
    """Found by the benchmark: SDK names used as values weren't recorded."""
    src = (
        "import openai\nimport stripe\n"
        "kinds = (openai.types.Completion, openai.types.chat.ChatCompletion)\n"
        "ok = isinstance(x, stripe.Charge) and stripe.api_version\n"
        "client = openai.OpenAI()\n"
        "handler = client.chat.completions\n"
    )
    assert [s for _, s in calls(src)] == [
        "openai.types.Completion",
        "openai.types.chat.ChatCompletion",
        "stripe.Charge",
        "stripe.api_version",
        "openai.OpenAI",
    ]


def test_type_annotations_are_references():
    src = (
        "from google.genai import types as gt\nimport openai\n"
        "def f(part: gt.Part, n: int) -> openai.types.Completion: ...\n"
        "x: gt.Content | None = None\n"
    )
    assert [s for _, s in calls(src)] == [
        "google.genai.types.Part",
        "openai.types.Completion",
        "google.genai.types.Content",
    ]

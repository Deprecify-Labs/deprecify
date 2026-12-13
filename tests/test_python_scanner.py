from deprecify.scanner.python import scan_source


def symbols(source: str) -> list[tuple[str, str]]:
    return [(api.provider, site.symbol) for api, site in scan_source(source, "app.py")]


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
    found = symbols("from google import genai\n")
    # `from google import genai` imports module `google`, which is not the SDK itself
    assert found == []
    found = symbols("import google.genai\ngoogle.genai.Client()\n")
    assert ("google-genai", "google.genai.Client") in found


def test_unknown_libraries_are_ignored():
    assert symbols("import requests\nrequests.get('https://example.com')\n") == []


def test_line_numbers():
    sites = scan_source("\n\nimport stripe\n", "app.py")
    assert sites[0][1].line == 3


def test_relative_imports_are_ignored():
    assert symbols("from .stripe import helper\n") == []

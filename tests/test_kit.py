"""Provider migration kits: drafting one from two specs, loading it, and fixing code with it."""

import json
import tomllib

import pytest
import yaml
from typer.testing import CliRunner

from deprecify.cli import app
from deprecify.deprecations import KnowledgeBaseError, check
from deprecify.kit import workflow as workflow_module
from deprecify.kit.draft import draft
from deprecify.kit.load import Rename, knowledge_base, load_kit
from deprecify.kit.recipe import KitRecipe, apply
from deprecify.kit.workflow import ref, workflow
from deprecify.migrate import migrate

runner = CliRunner()


def _op(op_id, deprecated=False):
    operation = {"operationId": op_id, "responses": {"200": {"description": "ok"}}}
    return {**operation, "deprecated": True} if deprecated else operation


def _spec(paths):
    return {"openapi": "3.1.0", "info": {"title": "Pay", "version": "1"},
            "servers": [{"url": "https://api.stripe.com"}], "paths": paths}  # fmt: skip


OLD = _spec({"/v1/charges/{charge}/capture": {"post": _op("CaptureCharge")},
             "/v1/sources": {"get": _op("ListSources")},
             "/v1/customers": {"get": _op("ListCustomers")}})  # fmt: skip
NEW = _spec({"/v2/payments/{charge}/capture": {"post": _op("CaptureCharge")},
             "/v1/customers": {"get": _op("ListCustomers", deprecated=True)}})  # fmt: skip
KIT = """provider = "stripe"

[[deprecation]]
id = "stripe-capture-v1"
title = "Capturing a charge moved to /v2/payments"
kind = "shutdown"
source = "https://stripe.com/docs/upgrades"
symbols.http = ["https://api.stripe.com/v1/charges"]
symbols.pypi = ["stripe.Charge.capture"]

[[rename]]
deprecation = "stripe-capture-v1"
url = ["/v1/charges/{charge}/capture", "/v2/payments/{charge}/capture"]

[[rename]]
deprecation = "stripe-capture-v1"
call = ["capture_charge", "capture_payment"]
"""
APP = """import requests


def capture(cid):
    return requests.post(f"https://api.stripe.com/v1/charges/{cid}/capture")


def listed():
    return requests.get("https://api.stripe.com/v1/charges")
"""


def test_a_draft_from_two_specs_loads_as_a_kit(tmp_path):
    text = draft(OLD, NEW, "stripe", "https://stripe.com/docs/upgrades")
    document = tomllib.loads(text)
    titles = {entry["id"]: (entry["kind"], entry["title"]) for entry in document["deprecation"]}
    assert titles == {
        "stripe-capturecharge": ("shutdown", "POST /v1/charges/{charge}/capture was removed"),
        "stripe-listsources": ("shutdown", "GET /v1/sources was removed"),
        "stripe-listcustomers": ("deprecation", "GET /v1/customers is deprecated"),
    }
    moved = next(e for e in document["deprecation"] if e["id"] == "stripe-capturecharge")
    assert moved["replacement"] == "POST /v2/payments/{charge}/capture."
    assert moved["symbols"]["http"] == ["https://api.stripe.com/v1/charges"]
    assert "matches its neighbours: narrow it" in text  # a path parameter widens the prefix
    assert document["rename"] == [{"deprecation": "stripe-capturecharge",
                                   "url": ["/v1/charges/{charge}/capture",
                                           "/v2/payments/{charge}/capture"]}]  # fmt: skip
    (tmp_path / "kit.toml").write_text(text, encoding="utf-8")
    assert len(load_kit(tmp_path / "kit.toml").entries) == 3


def test_renames_fit_what_code_puts_in_a_path():
    url = Rename("x", "url", "/v1/charges/{charge}/capture", "/v2/payments/{charge}/capture")
    assert (
        apply(url, 'f"https://h/v1/charges/{cid}/capture"')
        == 'f"https://h/v2/payments/{cid}/capture"'
    )
    assert apply(url, "`/v1/charges/${id}/capture`") == "`/v2/payments/${id}/capture`"
    assert apply(url, '"/v1/charges/ch_1/capture"') == '"/v2/payments/ch_1/capture"'
    assert apply(url, '"/v1/charges/ch_1/capture-all"') == '"/v1/charges/ch_1/capture-all"'
    assert apply(url, '"/v1/charges"') == '"/v1/charges"'
    call = Rename("x", "call", "capture_charge", "capture_payment")
    assert apply(call, "client.capture_charge (id)") == "client.capture_payment (id)"
    assert (
        apply(call, "precapture_charge(id); capture_charge")
        == "precapture_charge(id); capture_charge"
    )


RENAME = '[[rename]]\ndeprecation = "stripe-capture-v1"\n'


@pytest.mark.parametrize("bad, message", [
    ('provider = "stripe"\n', "at least one [[deprecation]]"),
    ('provider = "stripe"\nextra = 1\n', "a kit holds"),
    (KIT + '[[rename]]\ndeprecation = "other"\ncall = ["a", "b"]\n', "names one of the kit's"),
    (KIT + RENAME + 'call = ["a.b", "c"]\n', "name methods"),
    (KIT + RENAME + 'url = ["v1", "/v2"]\n', "starting with /"),
    (KIT.replace('kind = "shutdown"', 'kind = "gone"'), "kind must be one of"),
])  # fmt: skip
def test_a_kit_that_is_wrong_says_how(tmp_path, bad, message):
    (tmp_path / "kit.toml").write_text(bad, encoding="utf-8")
    with pytest.raises(KnowledgeBaseError, match=message.replace("[", r"\[")):
        load_kit(tmp_path / "kit.toml")


def test_a_kit_cant_reuse_a_shipped_id(tmp_path):
    (tmp_path / "kit.toml").write_text(
        KIT.replace("stripe-capture-v1", "stripe-sources-api"), encoding="utf-8"
    )
    with pytest.raises(KnowledgeBaseError, match="reuses ids already known"):
        knowledge_base([load_kit(tmp_path / "kit.toml")])


def test_check_and_migrate_with_a_kit(tmp_path):
    (tmp_path / "kit.toml").write_text(KIT, encoding="utf-8")
    repo = tmp_path / "app"
    repo.mkdir()
    (repo / "pay.py").write_text(APP, encoding="utf-8")
    kit = load_kit(tmp_path / "kit.toml")
    known = knowledge_base([kit])
    found = check(repo, knowledge_base=known)
    assert {f.deprecation.id for f in found.findings} == {"stripe-capture-v1"}
    report = migrate(repo, knowledge_base=known, extra=[KitRecipe([kit])])
    (change,) = report.changes
    assert "/v2/payments/{cid}/capture" in change.after
    assert 'get("https://api.stripe.com/v1/charges")' in change.after  # no rename fits: left
    notes = [note.message for note in report.notes]
    assert any(n.startswith("/v1/charges/{charge}/capture -> ") for n in notes)
    assert "Not changed: no rename in the kit fits this line" in notes


SOURCE = "https://stripe.com/docs/upgrades"


def test_the_kit_commands(tmp_path):
    (tmp_path / "old.json").write_text(json.dumps(OLD), encoding="utf-8")
    (tmp_path / "new.json").write_text(json.dumps(NEW), encoding="utf-8")
    kit = tmp_path / "kit.toml"
    args = ["kit", "init", str(tmp_path / "old.json"), str(tmp_path / "new.json"),
            "-p", "stripe", "--source", SOURCE, "-o", str(kit)]  # fmt: skip
    assert runner.invoke(app, args).exit_code == 0
    result = runner.invoke(app, ["kit", "check", str(kit)])
    assert "3 deprecations and 1 renames, for stripe" in result.output
    bad = runner.invoke(app, [*args[:-4], "--source", "http://x"])
    assert bad.exit_code == 2 and "https://" in bad.output
    listed = runner.invoke(app, ["migrate", "--list", "--kit", str(kit)])
    assert "provider-kit" in listed.output and "stripe-capturecharge" in listed.output
    repo = tmp_path / "app"
    repo.mkdir()
    (repo / "pay.py").write_text(APP, encoding="utf-8")
    shown = runner.invoke(app, ["migrate", str(repo), "--kit", str(kit)])
    assert (
        '+    return requests.post(f"https://api.stripe.com/v2/payments/{cid}/capture")'
        in shown.output
    )
    checked = runner.invoke(app, ["check", str(repo), "--kit", str(kit), "--json"])
    assert "stripe-capturecharge" in checked.output
    (tmp_path / "broken.toml").write_text('provider = "stripe"\n', encoding="utf-8")
    assert (
        runner.invoke(app, ["check", str(repo), "--kit", str(tmp_path / "broken.toml")]).exit_code
        == 2
    )


def test_the_workflow_customers_copy_in(tmp_path):
    text = workflow("Stripe", "https://stripe.com/deprecify/kit.toml")
    flow = yaml.safe_load(text)
    step = flow["jobs"]["migrate"]["steps"][1]
    assert step["with"] == {"mode": "migrate", "kit": "https://stripe.com/deprecify/kit.toml"}
    assert flow["permissions"] == {"contents": "write", "pull-requests": "write"}
    assert flow["jobs"]["migrate"]["steps"][1]["uses"] == f"Deprecify-Labs/deprecify@{ref()}"
    result = runner.invoke(app, ["kit", "action", "http://stripe.com/kit.toml"])
    assert result.exit_code == 2
    out = tmp_path / "flow.yml"
    assert (
        runner.invoke(
            app, ["kit", "action", "https://x.dev/k.toml", "-p", "X", "-o", str(out)]
        ).exit_code
        == 0
    )
    assert out.read_text(encoding="utf-8").startswith("# Fixes code that uses X's deprecated API")


@pytest.mark.parametrize(
    ("installed", "expected"),
    [("0.9.0", "v0.9.0"), ("1.2.3", "v1.2.3"), ("0.9.1.dev0", "main"), ("0.0.0", "main")],
)
def test_the_workflow_pins_the_release_that_wrote_it(monkeypatch, installed, expected):
    monkeypatch.setattr(workflow_module, "version", lambda _name: installed)
    assert ref() == expected

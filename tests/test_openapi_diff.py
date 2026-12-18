"""`deprecify diff`: every rule, checked on small hand-written OpenAPI documents."""

import copy
import json
from datetime import date
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from deprecify.cli import app
from deprecify.dates import find_dates
from deprecify.openapi import SpecError, diff, diff_documents, load_spec

runner = CliRunner()

BASE = {
    "openapi": "3.1.0",
    "info": {"title": "Shop", "version": "1.0"},
    "security": [{"apiKey": []}],
    "components": {
        "securitySchemes": {"apiKey": {"type": "apiKey", "in": "header", "name": "X-Key"}},
        "schemas": {
            "Order": {
                "type": "object",
                "required": ["id", "status"],
                "properties": {
                    "id": {"type": "string"},
                    "status": {"type": "string", "enum": ["open", "paid"]},
                    "parent": {"$ref": "#/components/schemas/Order"},  # recursive
                },
            },
        },
    },
    "paths": {
        "/orders/{id}": {
            "parameters": [{"name": "id", "in": "path", "required": True, "schema": {}}],
            "get": {
                "parameters": [{"name": "expand", "in": "query", "schema": {"type": "string"}}],
                "responses": {
                    "200": {
                        "content": {
                            "application/json": {"schema": {"$ref": "#/components/schemas/Order"}}
                        }
                    }
                },
            },
        },
        "/orders": {
            "post": {
                "requestBody": {
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "amount": {"type": "number"},
                                    "currency": {"type": "string", "enum": ["usd", "eur"]},
                                    "note": {"type": "string"},
                                    "item": {"oneOf": [{"title": "Book"}, {"title": "Pen"}]},
                                },
                            }
                        }
                    }
                },
                "responses": {"201": {"description": "Created"}},
            },
        },
    },
}


def changed(edit) -> list[tuple[str, str, str, str]]:
    new = copy.deepcopy(BASE)
    edit(new)
    report = diff_documents(BASE, new)
    return [(c.level, c.rule, c.operation, c.where) for c in report.changes]


def schema(doc: dict) -> dict:
    return doc["components"]["schemas"]["Order"]


def body(doc: dict) -> dict:
    return doc["paths"]["/orders"]["post"]["requestBody"]["content"]["application/json"]["schema"]


def test_identical_specs_and_spelling_changes_are_not_changes():
    assert changed(lambda d: None) == []

    def to_const_and_rename(d):
        schema(d)["properties"]["id"] = {"type": "string", "const": "x"}
        schema(d)["properties"]["id"] = {"type": "string"}
        item = d["paths"].pop("/orders/{id}")
        item["parameters"][0]["name"] = "order"
        d["paths"]["/orders/{order}"] = item  # renaming a path parameter isn't a change

    assert changed(to_const_and_rename) == []


def test_operations_removed_added_and_deprecated_with_a_date():
    def edit(d):
        d["paths"]["/orders"]["post"]["deprecated"] = True
        d["paths"]["/orders"]["post"]["description"] = (
            "Creates an order.\n\nDeprecated. We will shut down this endpoint on November 30, 2026."
        )
        d["paths"]["/refunds"] = {"post": {"responses": {"200": {"description": "ok"}}}}
        del d["paths"]["/orders/{id}"]

    assert changed(edit) == [
        ("breaking", "operation-removed", "GET /orders/{id}", "operation"),
        ("deprecation", "operation-deprecated", "POST /orders", "operation"),
        ("safe", "operation-added", "POST /refunds", "operation"),
    ]
    new = copy.deepcopy(BASE)
    edit(new)
    deprecated = next(c for c in diff_documents(BASE, new).changes if c.level == "deprecation")
    assert deprecated.sunset == date(2026, 11, 30)


def test_sunset_from_an_extension_or_a_sunset_header():
    def edit(d):
        op = d["paths"]["/orders"]["post"]
        op["deprecated"] = True
        op["responses"]["201"]["headers"] = {"Sunset": {"example": "Sat, 01 May 2027 00:00:00 GMT"}}

    new = copy.deepcopy(BASE)
    edit(new)
    assert diff_documents(BASE, new).changes[0].sunset == date(2027, 5, 1)
    new["paths"]["/orders"]["post"]["x-sunset"] = "2027-02-01"
    assert diff_documents(BASE, new).changes[0].sunset == date(2027, 2, 1)


def test_parameters():
    def edit(d):
        op = d["paths"]["/orders/{id}"]["get"]
        op["parameters"] = [
            {"name": "limit", "in": "query", "required": True, "schema": {"type": "integer"}},
            {"name": "page", "in": "query", "schema": {"type": "integer"}},
        ]

    assert changed(edit) == [
        ("breaking", "parameter-removed", "GET /orders/{id}", "parameter query.expand"),
        ("breaking", "required-parameter-added", "GET /orders/{id}", "parameter query.limit"),
        ("safe", "parameter-added", "GET /orders/{id}", "parameter query.page"),
    ]

    def stricter(d):
        param = d["paths"]["/orders/{id}"]["get"]["parameters"][0]
        param.update(required=True, deprecated=True, schema={"type": "string", "enum": ["items"]})

    assert [r for _, r, _, _ in changed(stricter)] == [
        "parameter-now-required",
        "request-enum-added",
        "parameter-deprecated",
    ]


def test_request_bodies_break_when_they_accept_less():
    def edit(d):
        props = body(d)["properties"]
        del props["note"]
        props["currency"]["enum"] = ["usd"]
        props["amount"]["type"] = "integer"
        props["sku"] = {"type": "string"}
        props["customer"] = {"type": "string"}
        body(d)["required"] = ["customer"]
        props["item"]["oneOf"] = [{"title": "Book"}]
        d["paths"]["/orders"]["post"]["requestBody"]["required"] = True

    assert [(level, rule, where) for level, rule, _, where in changed(edit)] == [
        ("breaking", "request-body-now-required", "request body"),
        ("breaking", "request-type-narrowed", "request body: amount"),
        ("breaking", "request-enum-value-removed", "request body: currency"),
        ("breaking", "required-property-added", "request body: customer"),
        ("breaking", "request-variant-removed", "request body: item"),
        ("breaking", "request-property-removed", "request body: note"),
        ("safe", "request-property-added", "request body: sku"),
    ]


def test_responses_break_when_they_provide_less():
    def edit(d):
        order = schema(d)
        order["required"] = ["id"]
        order["properties"]["status"]["enum"] = ["open", "paid", "refunded"]
        order["properties"]["id"]["type"] = ["string", "null"]
        order["properties"]["total"] = {"type": "number", "deprecated": True}
        del order["properties"]["parent"]

    assert [(level, rule, where) for level, rule, _, where in changed(edit)] == [
        ("breaking", "response-type-widened", "response 200: id"),
        ("breaking", "response-property-removed", "response 200: parent"),
        ("breaking", "response-property-now-optional", "response 200: status"),
        ("safe", "response-enum-value-added", "response 200: status"),
        ("safe", "response-property-added", "response 200: total"),
    ]

    def gone(d):
        del d["paths"]["/orders/{id}"]["get"]["responses"]["200"]

    assert [r for _, r, _, _ in changed(gone)] == ["success-response-removed"]


def test_widening_a_request_type_is_safe():
    assert changed(lambda d: body(d)["properties"]["amount"].update(type=["number", "null"])) == []
    assert changed(lambda d: body(d)["properties"]["note"].pop("type")) == []


def test_authentication():
    def oauth_only(d):
        d["components"]["securitySchemes"]["oauth"] = {"type": "oauth2", "flows": {}}
        d["security"] = [{"oauth": []}]

    assert [r for _, r, _, _ in changed(oauth_only)] == ["security-changed", "security-changed"]
    assert changed(lambda d: d.update(security=[{"apiKey": []}, {"oauth": []}])) == []
    assert changed(lambda d: d.update(security=[])) == []  # no auth needed: nobody breaks
    removed = changed(lambda d: d["components"]["securitySchemes"].clear())
    assert ("breaking", "security-scheme-removed", "", "components.securitySchemes") in removed


def test_loading_json_yaml_and_bad_documents(tmp_path: Path):
    (tmp_path / "a.json").write_text(json.dumps(BASE), encoding="utf-8")
    (tmp_path / "b.yaml").write_text(yaml.safe_dump(BASE), encoding="utf-8")
    assert load_spec(str(tmp_path / "b.yaml")) == BASE
    assert diff(str(tmp_path / "a.json"), str(tmp_path / "b.yaml")).changes == []
    (tmp_path / "old.yaml").write_text("swagger: '2.0'\n", encoding="utf-8")
    (tmp_path / "list.yaml").write_text("- 1\n", encoding="utf-8")
    (tmp_path / "bad.yaml").write_text("a: [1,\n", encoding="utf-8")
    cases = [
        ("old.yaml", "Swagger 2.0"),
        ("list.yaml", "not an OpenAPI"),
        ("bad.yaml", "not valid JSON or YAML"),
        ("missing.yaml", "no such file"),
    ]
    for name, message in cases:
        with pytest.raises(SpecError, match=message):
            load_spec(str(tmp_path / name))
    with pytest.raises(SpecError, match="https"):
        load_spec("http://example.com/openapi.json")


def test_cli_formats_and_fail_on(tmp_path: Path):
    new = copy.deepcopy(BASE)
    del new["paths"]["/orders/{id}"]
    new["paths"]["/orders"]["post"]["deprecated"] = True
    old_file, new_file = tmp_path / "old.json", tmp_path / "new.yaml"
    old_file.write_text(json.dumps(BASE), encoding="utf-8")
    new_file.write_text(yaml.safe_dump(new), encoding="utf-8")
    text = runner.invoke(app, ["diff", str(old_file), str(new_file)])
    assert text.exit_code == 0 and "BREAKING CHANGES (1)" in text.stdout
    assert "  GET /orders/{id}\n    operation: Removed: calls to it will fail." in text.stdout
    md = runner.invoke(app, ["diff", str(old_file), str(new_file), "-f", "markdown"]).stdout
    assert md.startswith("## API changes: version 1.0 → 1.0") and "### Deprecations (1)" in md
    data = json.loads(runner.invoke(app, ["diff", str(old_file), str(new_file), "--json"]).stdout)
    assert data["summary"] == {"breaking": 1, "deprecation": 1, "safe": 0}
    fail = ["diff", str(old_file), str(new_file), "--fail-on"]
    assert runner.invoke(app, [*fail, "breaking"]).exit_code == 1
    assert (
        runner.invoke(
            app, ["diff", str(old_file), str(old_file), "--fail-on", "deprecation"]
        ).exit_code
        == 0
    )
    assert runner.invoke(app, ["diff", str(old_file), str(tmp_path / "nope.json")]).exit_code == 2


def test_dates_in_prose():
    text = "Shut down on November 30th, 2026; announced 1 Jun 2026; gpt-4o-2024-08-06; 2027-01-14."
    assert find_dates(text) == [date(2026, 11, 30), date(2026, 6, 1), date(2027, 1, 14)]


def test_allof_variants_and_odd_references():
    from deprecify.openapi.refs import Resolver

    def edit(d):
        schemas = d["components"]["schemas"]
        schemas["Card"] = {"type": "object", "properties": {"type": {"const": "card"}}}
        schemas["Base"] = {
            "type": "object", "required": ["id"], "properties": {"id": {"type": "string"}}
        }  # fmt: skip
        props = body(d)["properties"]
        props["method"] = {"anyOf": [{"$ref": "#/components/schemas/Card"}, {}]}
        props["wallet"] = {"allOf": [{"$ref": "#/components/schemas/Base"}]}

    def narrower(d):
        edit(d)
        d["components"]["schemas"]["Base"]["properties"]["id"] = {"type": "integer"}
        body(d)["properties"]["method"]["anyOf"] = [{"properties": {"type": {"const": "bank"}}}]

    old = copy.deepcopy(BASE)
    edit(old)
    new = copy.deepcopy(BASE)
    narrower(new)
    rules = [(c.rule, c.where) for c in diff_documents(old, new).changes]
    assert ("request-variant-removed", "request body: method") in rules
    assert any(where == "request body: wallet.id" for _, where in rules)  # through allOf

    doc = {"a/b": {"x": 1}, "list": [{"y": 2}], "loop": {"$ref": "#/loop"}}
    resolver = Resolver(doc)
    assert resolver.pointer("#/a~1b/x") == 1 and resolver.pointer("#/list/0/y") == 2
    assert resolver.pointer("other.yaml#/x") == {} and resolver.pointer("#/missing") == {}
    assert resolver.resolve({"$ref": "#/loop"}) == ({}, "loop")

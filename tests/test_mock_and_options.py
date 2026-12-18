"""The mock API server, `--mock`, `--allow-llm`, the dashboard's key setting, and the
verification output."""

import json
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

import keyring
import pytest
from starlette.testclient import TestClient
from typer.testing import CliRunner

from deprecify.cli import app
from deprecify.migrate import MigrationReport
from deprecify.mock.server import serve
from deprecify.mock.synth import example, response
from deprecify.output import verify_text
from deprecify.ui import serve as ui_serve
from deprecify.ui.server import create_app
from deprecify.ui.state import State
from deprecify.verify import BROKEN, REVIEW, VERIFIED, Label, Verification
from deprecify.verify.mocks import place
from deprecify.verify.runner import Run
from tests.test_ai import Memory

runner = CliRunner()
SPEC = {
    "openapi": "3.1.0",
    "servers": [{"url": "https://api.example.com/v1"}],
    "paths": {
        "/things": {"get": {"responses": {"200": {"content": {"application/json": {
            "schema": {"$ref": "#/components/schemas/List"}}}}}}},
        "/things/{id}": {"delete": {"responses": {"204": {}}},
                         "get": {"responses": {"200": {"content": {"application/json": {
                             "example": {"id": "given"}}}}}}},
    },
    "components": {"schemas": {
        "List": {"type": "object", "properties": {
            "data": {"type": "array", "items": {"$ref": "#/components/schemas/Thing"}},
            "next": {"type": ["string", "null"], "format": "uri"}}},
        "Thing": {"allOf": [{"type": "object", "properties": {"id": {"type": "string"}}},
                            {"type": "object", "properties": {
                                "kind": {"enum": ["a", "b"]}, "n": {"type": "integer"},
                                "ok": {"type": "boolean"}, "when": {"type": "string",
                                                                   "format": "date-time"},
                                "any": {"oneOf": [{"const": 3}, {"type": "string"}]}}}]},
        "Loop": {"type": "object", "properties": {"me": {"$ref": "#/components/schemas/Loop"}}},
    }},
}  # fmt: skip


def test_examples_come_from_the_schema():
    status, body = response(SPEC["paths"]["/things"]["get"], SPEC)
    assert status == 200 and body == {"data": [{"id": "string", "kind": "a", "n": 0, "ok": False,
        "when": "2026-01-01T00:00:00Z", "any": 3}], "next": "https://example.com"}  # fmt: skip
    assert response(SPEC["paths"]["/things/{id}"]["get"], SPEC) == (200, {"id": "given"})
    assert response(SPEC["paths"]["/things/{id}"]["delete"], SPEC) == (204, None)
    looped = example({"$ref": "#/components/schemas/Loop"}, SPEC)
    depth = 0
    while isinstance(looped, dict):
        looped, depth = looped["me"], depth + 1
    assert depth <= 10


def test_the_server_answers_over_http(tmp_path):
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps(SPEC), encoding="utf-8")
    server = serve(str(spec), 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}/v1"
    try:
        with urllib.request.urlopen(base + "/things") as answer:
            assert json.load(answer)["data"][0]["kind"] == "a"
        request = urllib.request.Request(base + "/things/42", method="DELETE")
        with urllib.request.urlopen(request) as answer:
            assert answer.status == 204
        with pytest.raises(urllib.error.HTTPError) as missing:
            urllib.request.urlopen(base + "/nope")
        assert missing.value.code == 404
    finally:
        server.shutdown()


def test_mocks_are_placed_in_the_copy(tmp_path):
    script = place(tmp_path, {"openai": SPEC, "anthropic": {"servers": []}})
    files = sorted(p.name for p in (tmp_path / ".deprecify" / "mock").iterdir())
    assert files == ["anthropic.json", "checks.py", "openai.json", "server.py", "synth.py"]
    lines = script.splitlines()
    assert lines[0].endswith("anthropic.json 4010 &") and "4011 &" in lines[3]
    assert "export OPENAI_BASE_URL=http://127.0.0.1:4011/v1" in lines
    assert "export OPENAI_API_BASE=http://127.0.0.1:4011/v1" in lines and lines[-1] == "sleep 1"
    assert place(tmp_path, {}) == ""


def test_the_options_say_what_they_need(tmp_path, monkeypatch):
    (tmp_path / "app.py").write_text("import openai\nopenai.Model.list()\n", encoding="utf-8")
    for args, error in [
        (["--allow-llm"], "--allow-llm needs --verify"),
        (["--verify", "--mock", "stripe=spec.json"], "--mock takes PROVIDER=SPEC"),
        (["--verify", "--mock", f"openai={tmp_path / 'missing.json'}"], "missing.json"),
    ]:
        result = runner.invoke(app, ["migrate", str(tmp_path), *args])
        assert result.exit_code == 2 and error in result.output, result.output
    for module in ("deprecify.ai.model", "anthropic"):
        monkeypatch.setitem(sys.modules, module, None)
    result = runner.invoke(app, ["migrate", str(tmp_path), "--verify", "--allow-llm"])
    assert result.exit_code == 2 and "--allow-llm needs the 'ai' extra" in result.output
    assert '"deprecify[ai]"' in result.output


def test_the_dashboard_saves_a_key_and_never_shows_it(tmp_path, monkeypatch):
    previous = keyring.get_keyring()
    keyring.set_keyring(Memory())
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    try:
        state = State(tmp_path, [])
        token = "test-token-0123456789"
        client = TestClient(create_app(state, token, ui_serve.allowed_hosts("127.0.0.1", 8787)),
                            base_url="http://127.0.0.1:8787",
                            headers={"Authorization": f"Bearer {token}"})  # fmt: skip
        assert client.get("/api/ai-key").json()["saved"] is False
        assert client.get("/api/ai-key", headers={"Authorization": ""}).status_code == 401
        secret = "sk-ant-test-0123456789"
        saved = client.post("/api/ai-key", json={"key": secret})
        assert saved.json()["saved"] is True and secret not in saved.text
        assert secret not in client.get("/api/ai-key").text
        for body in ({"key": "two words"}, {"key": ""}, {"nope": 1}, ["x"]):
            assert client.post("/api/ai-key", json=body).status_code == 400
        assert client.delete("/api/ai-key").json()["saved"] is False
    finally:
        keyring.set_keyring(previous)


def test_the_verification_output():
    run = Run({"t::a": "passed", "t::b": "failed"})
    result = Verification("a sandbox", MigrationReport("/repo", []), before=run, after=run)
    result.labels = [Label("app.py", ["r"], VERIFIED, "passing tests ran every change"),
                     Label("b.py", ["r"], REVIEW, "no passing test ran this change")]  # fmt: skip
    result.ai = [Label("c.py", ["ai:x"], BROKEN, "made t::b fail: not applied")]
    result.ai_notes = ["d.py:f: no AI fix for x: it needs a redesign"]
    result.broken = {"model-ids": {"t::a", "t::b", "t::c", "t::d"}}
    text = "\n".join(verify_text.render(result))
    assert "before: 1 failed, 1 passed" in text and "✔ verified     app.py" in text
    assert "c.py (ai:x): made t::b fail: not applied" in text and "· d.py:f" in text
    assert "model-ids made t::a, t::b, t::c and 1 more fail: not applied" in text
    summary = verify_text.summary(result)
    assert summary == ("1 change verified; 1 change needs review; 1 recipe left out for "
                       "breaking tests; 0 of 1 AI fix applied.")  # fmt: skip
    data = verify_text.to_dict(result)
    assert data["broken"]["model-ids"][0] == "t::a" and data["ai"][0]["label"] == BROKEN
    assert (
        verify_text.render(Verification("s", MigrationReport("/r", []), error="no"))[-1] == "  no"
    )
    assert Path(__file__).name  # keeps pytest's rewriting quiet about unused imports


def test_allow_llm_builds_a_proposer_with_its_limits(tmp_path, monkeypatch):
    from deprecify.ai import model as model_module
    from deprecify.cli.ai_options import proposer

    class Fake:
        name = "fake"

        def __init__(self, key=None):
            self.key = key

    monkeypatch.setattr(model_module, "ClaudeModel", Fake)
    monkeypatch.setenv("DEPRECIFY_MONTHLY_CAP", "7.5")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    (tmp_path / "app.py").write_text("import openai\n", encoding="utf-8")
    said = []
    propose = proposer(tmp_path, True, 1.25, None, 3, [], said.append)
    assert callable(propose) and said[0].endswith("at most $1.25 this run")
    assert propose(MigrationReport(str(tmp_path), [])) == ([], [])

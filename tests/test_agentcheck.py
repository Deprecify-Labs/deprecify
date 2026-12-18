"""The agent integration check: tasks, docs, agents (recorded and Claude's loop, with a fake
client: no request leaves this machine), the mock's checks and log, scoring and reports."""

import json
import os
import shutil
import threading
import urllib.error
import urllib.request
from pathlib import Path
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from deprecify.agentcheck import tasks
from deprecify.agentcheck.agents import Recorded, brief, save
from deprecify.agentcheck.claude import MAX_TURNS, Claude
from deprecify.agentcheck.docs import PAGE, Docs
from deprecify.agentcheck.engine import agent_check
from deprecify.agentcheck.model import Attempt, Task
from deprecify.agentcheck.run import Ran
from deprecify.agentcheck.score import judge
from deprecify.cli import app
from deprecify.mock.server import serve
from deprecify.output import agent_html, agent_text

SPEC = {
    "openapi": "3.1.0",
    "info": {"title": "Notes API"},
    "servers": [{"url": "https://api.example.com/v1"}],
    "paths": {
        "/notes": {
            "post": {
                "operationId": "createNote",
                "summary": "Create a note.",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {"allOf": [{"type": "object", "required": ["text"]}]}
                        }
                    },
                },
                "responses": {
                    "200": {
                        "description": "ok",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {"id": {"type": "string"}},
                                }
                            }
                        },
                    }
                },
            },
            "get": {
                "operationId": "listNotes",
                "parameters": [{"name": "limit", "in": "query", "required": True}],
                "responses": {"200": {"description": "ok"}},
            },
        },
        "/notes/legacy": {
            "get": {
                "operationId": "oldNotes",
                "deprecated": True,
                "responses": {"200": {"description": "ok"}},
            }
        },
    },
}
CHAT = Task("note", "Create a note.", ["POST /notes"])
SUITE = tasks.Suite("Notes", [CHAT])


def test_tasks_from_a_file_or_the_spec(tmp_path):
    (tmp_path / "t.toml").write_text(
        'provider = "notes"\npackages = ["requests"]\n'
        '[[task]]\nid = "a"\nprompt = "p"\nexpect = ["POST /notes"]\n',
        encoding="utf-8",
    )
    suite = tasks.load(tmp_path / "t.toml")
    assert (suite.provider, suite.packages, suite.tasks[0].expect) == (
        "notes",
        ["requests"],
        ["POST /notes"],
    )
    (tmp_path / "bad.toml").write_text(
        '[[task]]\nid = "a"\nprompt = "p"\nexpect = ["notes"]\n', encoding="utf-8"
    )
    with pytest.raises(ValueError, match="look like 'POST /path'"):
        tasks.load(tmp_path / "bad.toml")
    derived = tasks.derive(SPEC)
    assert [t.expect[0] for t in derived.tasks] == ["GET /notes", "POST /notes"]
    assert derived.tasks[1].prompt.startswith(
        "Call the API's `createNote` operation once (Create a note)"
    )


def test_docs_come_in_pages(tmp_path):
    (tmp_path / "spec.json").write_text("x" * (PAGE + 10), encoding="utf-8")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "guide.md").write_text("# Guide", encoding="utf-8")
    (tmp_path / "docs" / "logo.png").write_bytes(b"\x89PNG")
    docs = Docs.gather(tmp_path / "spec.json", tmp_path / "docs")
    assert set(docs.files) == {"spec.json", "guide.md"}
    assert docs.read("spec.json").endswith(f"read again with start={PAGE}]")
    assert docs.read("spec.json", PAGE) == "x" * 10 and "No file named" in docs.read("nope")


def test_recorded_attempts_replay_in_turn(tmp_path):
    save(
        tmp_path / "r.json",
        "Claude",
        [Attempt("note", "print(1)", 2, 0.1), Attempt("note", "print(2)")],
    )
    agent = Recorded(tmp_path / "r.json")
    codes = [agent.solve(CHAT, SUITE, Docs({})).code for _ in range(3)]
    assert codes == ["print(1)", "print(2)", "print(1)"] and agent.name == "Claude (recorded)"
    assert agent.solve(Task("other", "p", ["GET /notes"]), SUITE, Docs({})).note
    assert "API_BASE_URL" in brief(CHAT, SUITE) and "standard library" in brief(CHAT, SUITE)


class Budget:
    def __init__(self, room: float = 100.0):
        self.room, self.charged = room, []

    def refuses(self, most: float):
        return None if most <= self.room else "over the limit"

    def charge(self, cost: float):
        self.charged.append(cost)


def _use(name, data, number):
    return SimpleNamespace(type="tool_use", name=name, input=data, id=f"t{number}")


class FakeClient:
    """Answers with scripted messages, and keeps every request it was sent."""

    def __init__(self, *replies):
        self.replies, self.sent = list(replies), []


class Stream:
    def __init__(self, message):
        self.message = message

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def get_final_message(self):
        return self.message


def _client(*replies):
    client = FakeClient(*replies)

    def stream(**request):
        client.sent.append({**request, "messages": list(request["messages"])})  # as it was then
        content, stop = client.replies.pop(0)
        usage = SimpleNamespace(input_tokens=1000, output_tokens=100)
        return Stream(
            SimpleNamespace(content=content, stop_reason=stop, model="claude-opus-5-5", usage=usage)
        )

    client.beta = SimpleNamespace(messages=SimpleNamespace(stream=stream))
    return client


def test_claudes_loop_reads_the_docs_then_submits():
    client = _client(
        ([_use("list_docs", {}, 1)], "tool_use"),
        ([_use("read_doc", {"name": "spec.json", "start": "x"}, 2)], "tool_use"),  # bad input
        ([SimpleNamespace(type="text", text="Thinking it over.")], "end_turn"),
        ([_use("submit", {"code": "print('hi')"}, 3)], "tool_use"),
    )
    budget = Budget()
    attempt = Claude(budget, client=client).solve(CHAT, SUITE, Docs({"spec.json": "{}"}))
    assert (attempt.code, attempt.turns) == ("print('hi')", 4) and len(budget.charged) == 4
    first = client.sent[0]
    assert first["model"] == "claude-opus-5-5" and first["fallbacks"] == "default"
    assert all(tool["eager_input_streaming"] for tool in first["tools"])
    results = client.sent[2]["messages"][-1]["content"]
    assert results[0]["is_error"] and "whole number" in results[0]["content"]
    assert client.sent[3]["messages"][-1]["content"].startswith("Use the tools")


def test_claude_stops_on_refusal_budget_and_turns():
    refused = Claude(Budget(), client=_client(([], "refusal"))).solve(CHAT, SUITE, Docs({}))
    assert refused.note == "Claude declined the task" and not refused.code
    broke = Claude(Budget(room=0.0), client=_client()).solve(CHAT, SUITE, Docs({}))
    assert broke.note.startswith("stopped before turn 1") and broke.turns == 0
    looping = _client(*[([_use("list_docs", {}, n)], "tool_use") for n in range(MAX_TURNS)])
    assert (
        Claude(Budget(), client=looping)
        .solve(CHAT, SUITE, Docs({}))
        .note.startswith("no program after")
    )


def test_the_mock_checks_requests_and_logs_them(tmp_path, monkeypatch):
    (tmp_path / "spec.json").write_text(json.dumps(SPEC), encoding="utf-8")
    monkeypatch.setenv("DEPRECIFY_MOCK_LOG", str(tmp_path / "log.jsonl"))
    server = serve(str(tmp_path / "spec.json"), 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}/v1"

    def call(method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(base + path, data=data, method=method)
        try:
            return urllib.request.urlopen(request).status
        except urllib.error.HTTPError as error:
            return error.code

    try:
        statuses = [
            call("POST", "/notes", {}),
            call("POST", "/notes", {"text": "x"}),
            call("GET", "/notes"),
            call("GET", "/notes?limit=2"),
            call("GET", "/notes/legacy"),
            call("GET", "/nope"),
        ]
    finally:
        server.shutdown()
    assert statuses == [400, 200, 400, 200, 200, 404]
    log = [
        json.loads(line)
        for line in (tmp_path / "log.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert log[0]["missing"] == ["body field 'text'"] and log[2]["missing"] == [
        "query parameter 'limit'"
    ]
    assert log[4]["deprecated"] and log[5] == {
        "operation": "GET /nope",
        "status": 404,
        "missing": [],
        "deprecated": False,
    }


def test_scoring_says_why_in_plain_words():
    good = judge(
        CHAT, Attempt("note", "print(1)"), Ran([{"operation": "POST /notes", "status": 200}], 0, "")
    )
    assert good.passed and not good.reasons
    lacking = judge(
        CHAT,
        Attempt("note", "x"),
        Ran([{"operation": "POST /notes", "status": 400, "missing": ["body field 'text'"]}], 1, ""),
    )
    assert lacking.reasons == [
        "called POST /notes, but it lacked body field 'text'",
        "the program exited with 1",
    ]
    invented = judge(
        CHAT,
        Attempt("note", "x"),
        Ran(
            [
                {"operation": "POST /note", "status": 404},
                {"operation": "GET /notes/legacy", "status": 200, "deprecated": True},
            ],
            124,
            "",
        ),
    )
    assert invented.unknown == ["POST /note"] and invented.deprecated_operations == [
        "GET /notes/legacy"
    ]
    assert "didn't finish in 60 seconds" in invented.reasons[-1]
    old = judge(
        CHAT,
        Attempt("note", "import openai\nopenai.ChatCompletion.create(model='m', messages=[])\n"),
        Ran([], 1, ""),
    )
    assert any(item.startswith("Module-level API classes") for item in old.deprecated_code)
    assert judge(CHAT, Attempt("note", "", note="Claude declined the task"), None).reasons == [
        "Claude declined the task"
    ]


class FakeSandbox:
    name = "a fake sandbox"

    def __init__(self):
        self.scripts = []

    def run(self, work, script, *, network, timeout, image):
        self.scripts.append((network, script))
        for folder in sorted((work / ".deprecify" / "attempts").glob("*")) if not network else ():
            code = (folder / "solution.py").read_text(encoding="utf-8")
            status = 200 if "good" in code else 404
            (folder / "log.jsonl").write_text(
                json.dumps({"operation": "POST /notes", "status": status}) + "\n", encoding="utf-8"
            )
            (folder / "exit").write_text("0\n" if status == 200 else "1\n", encoding="utf-8")
        return SimpleNamespace(code=0, output="")


def test_the_engine_and_its_reports(tmp_path):
    save(
        tmp_path / "r.json",
        "Agent",
        [Attempt("note", "# good"), Attempt("note", "# bad"), Attempt("note", "")],
    )
    suite = tasks.Suite("Notes", [CHAT, Task("ghost", "p", ["DELETE /ghosts"])])
    sandbox = FakeSandbox()
    report = agent_check(SPEC, suite, Docs({}), Recorded(tmp_path / "r.json"), sandbox, attempts=3)
    assert [o.passed for o in report.outcomes] == [True, False, False]
    assert report.skipped == ["ghost: the spec has no DELETE /ghosts"]
    assert sandbox.scripts[0][0] and not sandbox.scripts[1][0]  # install online, programs offline
    assert "DEPRECIFY_MOCK_LOG=.deprecify/attempts/0/log.jsonl" in sandbox.scripts[1][1]
    assert "API_BASE_URL=http://127.0.0.1:4010/v1" in sandbox.scripts[1][1]
    text = agent_text.render(report)
    assert "1 of 3 attempts worked (33%)" in text and "note: 1 of 3 worked" in text
    assert agent_text.to_dict(report)["passed"] == 1
    html = agent_html.render(report)
    assert "<pre><code># good</code></pre>" in html and "Not run" in html


def test_the_command_checks_its_options(tmp_path, monkeypatch):
    (tmp_path / "spec.json").write_text(json.dumps(SPEC), encoding="utf-8")
    runner = CliRunner()
    monkeypatch.setattr("deprecify.verify.Docker.available", staticmethod(lambda: False))
    result = runner.invoke(app, ["agent-check", str(tmp_path / "spec.json")])
    assert result.exit_code == 2 and "Docker" in result.output
    monkeypatch.setattr("deprecify.verify.Docker.available", staticmethod(lambda: True))
    result = runner.invoke(app, ["agent-check", str(tmp_path / "spec.json"), "--agent", "recorded"])
    assert result.exit_code == 2 and "--recorded" in result.output
    result = runner.invoke(app, ["agent-check", str(tmp_path / "spec.json"), "-f", "sarif"])
    assert result.exit_code == 2 and "text, json or html" in result.output


@pytest.mark.skipif(
    not os.environ.get("DEPRECIFY_DOCKER_TESTS") or not shutil.which("docker"),
    reason="set DEPRECIFY_DOCKER_TESTS=1, with Docker running",
)
def test_recorded_programs_run_against_the_mock_in_docker(tmp_path):
    good = (
        "import json, os, urllib.request\n"
        "r = urllib.request.Request(os.environ['API_BASE_URL'] + '/notes', "
        "data=json.dumps({'text': 'hi'}).encode(), headers={'Content-Type': 'application/json'})\n"
        "print(urllib.request.urlopen(r).read().decode())\n"
    )
    save(
        tmp_path / "r.json",
        "Agent",
        [Attempt("note", good), Attempt("note", good.replace("'text'", "'body'"))],
    )
    (tmp_path / "spec.json").write_text(json.dumps(SPEC), encoding="utf-8")
    from deprecify.verify import Docker

    report = agent_check(
        SPEC,
        SUITE,
        Docs.gather(tmp_path / "spec.json"),
        Recorded(tmp_path / "r.json"),
        Docker(Path.home() / ".cache" / "deprecify" / "uv"),
        attempts=2,
    )
    assert [o.passed for o in report.outcomes] == [True, False], report.skipped
    assert report.outcomes[1].reasons[0] == "called POST /notes, but it lacked body field 'text'"

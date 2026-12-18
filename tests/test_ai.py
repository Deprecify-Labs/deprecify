"""AI fixes: the prompt, splicing the reply in, limits, the model wrapper, keys, and the
proposer. Nothing here calls Anthropic's API or touches the real keychain."""

import json
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import keyring
import pytest
from keyring.backend import KeyringBackend
from typer.testing import CliRunner

from deprecify.ai import keys, patch, prompt
from deprecify.ai.budget import Budget, spent_this_month
from deprecify.ai.fallback import candidates, proposer
from deprecify.ai.model import MAX_TOKENS, ClaudeModel, Reply, dollars, most
from deprecify.cli import app
from deprecify.deprecations import check
from deprecify.migrate import MigrationReport

ASSISTANTS = """from openai import OpenAI

client = OpenAI()


def summarize(text):
    assistant = client.beta.assistants.create(model="gpt-6-luna", instructions=text)
    return assistant.id
"""
REWRITE = """Sure.
```python
import json
def summarize(text):
    response = client.responses.create(model="gpt-6-luna", input=text)
    return json.dumps(response.id)
```"""


class Memory(KeyringBackend):
    priority = 1

    def __init__(self):
        super().__init__()
        self.store = {}

    def get_password(self, service, name):
        return self.store.get((service, name))

    def set_password(self, service, name, password):
        self.store[(service, name)] = password

    def delete_password(self, service, name):
        del self.store[(service, name)]


@pytest.fixture
def keychain(monkeypatch):
    backend = Memory()
    previous = keyring.get_keyring()
    keyring.set_keyring(backend)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    yield backend
    keyring.set_keyring(previous)


def test_the_prompt_and_reading_the_reply():
    entry = SimpleNamespace(title="X shuts down", replacement="Y", source="https://e.com",
                            notes="Soon.", removed_in={"pypi": "1.0.0"})  # fmt: skip
    asked = prompt.ask(entry, "app.py", "def f():\n    pass", 7, ["import a"])
    for part in ("Notice: X shuts down", "What replaces it: Y", "Removed in: pypi 1.0.0",
                 "flagged line 7", "import a", "def f():"):  # fmt: skip
        assert part in asked
    code = REWRITE.split("```python\n")[1].split("```")[0].replace("import json\n", "").strip()
    assert prompt.parse(REWRITE) == (["import json"], code)
    assert prompt.parse("NO_CHANGE: it needs a new data model.") == "it needs a new data model."
    assert prompt.parse("I can't see enough of the code.") == "I can't see enough of the code."
    assert prompt.parse("```python\nimport os\n```") == "the reply held no code"


def test_splicing_a_rewrite_into_the_file():
    text = '"""Doc."""\n\nclass A:\n    @staticmethod\n    def f(x):\n        return x\n\nTOP = 1\n'
    where = patch.target(text, 6)
    assert (where.start, where.end, where.name, where.indent) == (4, 6, "f", "    ")
    assert patch.code_of(text, where).startswith("    @staticmethod")
    new = patch.splice(text, where, ["import os"], "@staticmethod\ndef f(x):\n    return os.sep")
    assert new.startswith('"""Doc."""\nimport os\n') and "        return os.sep" in new
    assert patch.splice(text, where, [], "def g(x):\n    return x") is None  # renamed
    assert patch.splice(text, where, [], "def f(x):\n  return (") is None  # doesn't parse
    top = patch.target(text, 8)
    assert (top.name, top.start) == (None, 8)
    assert patch.splice(text, top, [], "TOP = 2").endswith("TOP = 2\n")
    assert patch.target("def (:\n", 1) is None and patch.target(text, 2) is None


def test_limits_per_run_and_per_month(tmp_path):
    ledger = tmp_path / "spend.json"
    budget = Budget(1.00, 5.00, path=ledger)
    assert budget.refuses(0.40) is None
    budget.charge(0.75)
    assert "this run's limit is $1.00" in budget.refuses(0.40)
    assert spent_this_month(ledger) == 0.75
    ledger.write_text(
        json.dumps({next(iter(json.loads(ledger.read_text(encoding="utf-8")))): 4.9}),
        encoding="utf-8",
    )
    assert "of this month's $5.00 limit is spent" in Budget(9, 5, path=ledger).refuses(0.2)
    ledger.write_text("not json", encoding="utf-8")
    assert spent_this_month(ledger) == 0.0


def test_prices_and_the_most_a_fix_can_cost():
    assert dollars("claude-opus-5-5", 1_000_000, 1_000_000) == 24.00
    assert dollars("claude-opus-4-8", 1_000_000, 0) == 5.00  # a fallback model's rates
    assert most(0) == MAX_TOKENS * 25 / 1_000_000


def test_the_claude_wrapper_streams_and_handles_refusals():
    sent = {}

    def message(stop, text="ok"):
        usage = SimpleNamespace(input_tokens=1000, output_tokens=500)
        blocks = [SimpleNamespace(type="thinking"), SimpleNamespace(type="text", text=text)]
        return SimpleNamespace(
            stop_reason=stop, model="claude-opus-5-5", usage=usage, content=blocks
        )

    class Stream:
        def __init__(self, reply):
            self.reply = reply

        def get_final_message(self):
            return self.reply

    @contextmanager
    def stream(**kwargs):
        sent.update(kwargs)
        yield Stream(message(sent.get("stop", "end_turn")))

    client = SimpleNamespace(
        messages=SimpleNamespace(count_tokens=lambda **k: SimpleNamespace(input_tokens=42)),
        beta=SimpleNamespace(messages=SimpleNamespace(stream=stream)),
    )
    model = ClaudeModel(client=client)
    assert model.count("system", "prompt") == 42
    reply = model.complete("system", "prompt")
    assert (reply.text, reply.refused) == ("ok", False) and reply.cost == pytest.approx(0.014)
    assert sent["model"] == "claude-opus-5-5" and sent["fallbacks"] == "default"
    assert sent["betas"] == ["server-side-fallback-2026-07-01"]
    assert sent["output_config"] == {"effort": "high"} and sent["max_tokens"] == MAX_TOKENS
    sent["stop"] = "refusal"
    assert model.complete("system", "prompt").refused


def test_keys_live_in_the_keychain_and_are_never_shown(keychain, monkeypatch):
    runner = CliRunner()
    assert "ant auth login" in runner.invoke(app, ["key", "status"]).output
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    assert keys.source() == "ANTHROPIC_API_KEY"
    secret = "sk-ant-test-0123456789"
    result = runner.invoke(app, ["key", "set"], input=secret + "\n")
    assert result.exit_code == 0 and secret not in result.output
    assert keys.stored() == secret and "keychain" in keys.source()
    assert secret not in runner.invoke(app, ["key", "status"]).output
    assert runner.invoke(app, ["key", "set"], input="has space\n").exit_code == 2
    assert "Removed" in runner.invoke(app, ["key", "forget"]).output and keys.stored() is None
    assert "No key was saved" in runner.invoke(app, ["key", "forget"]).output


class Model:
    name = "fake-model"

    def __init__(self, replies):
        self.replies, self.asked = list(replies), []

    def count(self, system, ask):
        return 1000

    def complete(self, system, ask):
        self.asked.append(ask)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def _repo(tmp_path: Path) -> Path:
    files = {"app.py": ASSISTANTS, "other.py": ASSISTANTS.replace("summarize", "other"),
             "old.py": "import openai\nopenai.ChatCompletion.create(model='m', messages=[])\n",
             "requirements.txt": "openai>=1,<2\n"}  # fmt: skip
    for name, text in files.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    return tmp_path


def test_which_findings_are_asked_about(tmp_path):
    found = check(_repo(tmp_path))
    picked = [(entry.id, site.file) for entry, site in candidates(found)]
    assert picked == [("openai-assistants-api", "app.py"), ("openai-assistants-api", "other.py")]


def test_the_proposer(tmp_path):
    repo = _repo(tmp_path)
    found, said = check(repo), []
    model = Model([Reply(REWRITE, 0.10), Reply("NO_CHANGE: needs a redesign.", 0.05)])
    propose = proposer(repo, found, model, Budget(2, 20, path=tmp_path / "s.json"), say=said.append)
    changes, notes = propose(MigrationReport(str(repo), []))
    assert [(c.file, c.recipes) for c in changes] == [("app.py", ["ai:openai-assistants-api"])]
    assert "client.responses.create" in changes[0].after and "import json" in changes[0].after
    assert notes == ["other.py:other: no AI fix for openai-assistants-api: needs a redesign."]
    assert said[0].startswith("Asking fake-model to fix openai-assistants-api in app.py:summarize")
    assert spent_this_month(tmp_path / "s.json") == pytest.approx(0.15)


def test_the_proposer_stops_on_errors_and_limits(tmp_path):
    repo = _repo(tmp_path)
    found = check(repo)
    broke = proposer(repo, found, Model([RuntimeError("401 bad key")]),
                     Budget(2, 20, path=tmp_path / "a.json"))  # fmt: skip
    changes, notes = broke(MigrationReport(str(repo), []))
    assert changes == [] and notes == ["the AI request failed, so no more were sent: 401 bad key"]
    poor = proposer(repo, found, Model([]), Budget(0.10, 20, path=tmp_path / "b.json"))
    changes, notes = poor(MigrationReport(str(repo), []))
    assert changes == [] and all("this run's limit is $0.10" in note for note in notes)
    bad = proposer(repo, found, Model([Reply("```python\ndef renamed():\n    pass\n```", 0.1),
                                       Reply("", 0.1, refused=True)]),
                   Budget(2, 20, path=tmp_path / "c.json"))  # fmt: skip
    changes, notes = bad(MigrationReport(str(repo), []))
    assert changes == [] and "didn't fit the file" in notes[0] and "declined" in notes[1]

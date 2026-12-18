"""`deprecify check`: matching rules, deadlines, the knowledge-base format and the CLI."""

import json
import re
from datetime import date
from pathlib import Path

import pytest
from typer.testing import CliRunner

from deprecify.cli import app
from deprecify.deprecations import KnowledgeBaseError, bucket, check, load, when
from deprecify.deprecations.model import Deprecation
from deprecify.deprecations.patterns import matches_symbol, matches_url, site_symbol
from deprecify.models import CallSite

runner = CliRunner()
DAY = "2026-12-13"
LEGACY = """import openai
from openai import OpenAI
openai.ChatCompletion.create(model="gpt-4-32k", messages=[])
OpenAI().beta.assistants.create(model="gpt-4o")
"""


def _repo(tmp_path: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text, encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize(
    ("pattern", "symbol", "expected"),
    [
        ("openai.ChatCompletion", "openai.ChatCompletion.create", True),
        ("openai.ChatCompletion", "openai.ChatCompletions.create", False),
        ("openai.*.beta.assistants", "openai.AsyncOpenAI().beta.assistants.list", True),
        ("openai.*.beta.assistants", "openai.a.b.beta.assistants", False),
        ("openai**.beta.threads", "openai().beta.threads.create", True),
        ("@slack**.files.upload", "@slack/web-api.WebClient().files.uploadV2", False),
        ("langchain/chains", "langchain/chains/combine_documents", True),
        ("com.openai**.fineTuning()", "com.openai.client.OpenAIClient().fineTuning().jobs()", True),
    ],
)
def test_symbol_patterns(pattern, symbol, expected):
    assert matches_symbol(pattern, symbol) is expected


def test_import_sites_become_names_and_urls_match_by_path():
    def site(symbol):
        return site_symbol(CallSite("a", 1, symbol, "import"))

    assert site("from langchain import hub") == "langchain.hub"
    assert site('import "openai/beta/realtime/ws"') == "openai/beta/realtime/ws"
    assert site("import static com.x.Y.z") == "com.x.Y.z"
    assert site("import com.amazonaws.services.s3.*") == "com.amazonaws.services.s3"
    assert matches_url("https://api.openai.com/v1/threads", "https://api.openai.com/v1/threads/t")
    assert not matches_url(
        "https://api.openai.com/v1/threads", "https://api.openai.com/v1/threadsx"
    )


def test_deadline_buckets_and_wording():
    entry = Deprecation("x", "openai", "t", "shutdown", "https://e", sunset=date(2027, 1, 14))
    assert bucket(entry, date(2026, 12, 13)) == "within 90 days"
    assert bucket(entry, date(2026, 12, 20)) == "within 30 days"
    assert bucket(entry, date(2027, 1, 14)) == "overdue"
    assert bucket(entry, date(2026, 1, 1)) == "later"
    assert when(entry, date(2026, 12, 13)) == "14 Jan 2027 (in 32 days)"
    assert when(entry, date(2027, 1, 15)) == "14 Jan 2027 (1 day ago)"


def test_check_finds_symbols_models_and_http(tmp_path: Path):
    repo = _repo(
        tmp_path, {"app.py": LEGACY, "web/api.ts": 'fetch("https://api.openai.com/v1/threads");\n'}
    )
    report = check(repo, as_of=date(2026, 12, 13))
    ids = [f.deprecation.id for f in report.findings]
    assert ids[:3] == [
        "openai-python-v1-module-api",
        "openai-models-2025-06-06",
        "openai-assistants-api",
    ]
    assistants = report.findings[2]
    assert assistants.ecosystems == {"pypi", "npm"}
    assert [(s.file, s.line) for s in assistants.sites] == [("app.py", 4), ("web/api.ts", 1)]
    assert "openai-models-2027-01-14" in ids  # gpt-4o, within 90 days of 13 Dec 2026


def test_model_ids_need_an_ai_repo_and_the_right_prefix(tmp_path: Path):
    plain = _repo(tmp_path / "plain", {"build.py": 'LEVEL = "o3"\n'})
    assert check(plain, as_of=date(2026, 12, 13)).findings == []
    code = (
        'import groq\na = "groq/gemma-7b-it"\nb = "google/gemma-7b-it"\n'
        'c = "anthropic.claude-3-opus-20240229-v1:0"\n'
    )
    report = check(_repo(tmp_path / "ai", {"m.py": code}), as_of=date(2026, 12, 13))
    sites = [(s.line, s.symbol) for f in report.findings for s in f.sites if s.kind == "literal"]
    assert sites == [(2, "gemma-7b-it")]  # another host's model and Bedrock IDs don't count


def test_backticks_are_quotes_only_in_javascript(tmp_path: Path):
    files = {
        "a.py": 'import openai\n"""Use `gpt-4-32k` here."""\n',
        "b.ts": 'import OpenAI from "openai";\nconst m = `gpt-4-32k`;\n',
    }
    report = check(_repo(tmp_path, files), as_of=date(2026, 12, 13))
    assert [(s.file, s.line) for f in report.findings for s in f.sites] == [("b.ts", 2)]


def test_whole_sdk_entries_point_at_the_manifest_when_code_never_calls_it(tmp_path: Path):
    repo = _repo(
        tmp_path, {"package.json": '{\n  "dependencies": {\n    "aws-sdk": "^2.1"\n  }\n}\n'}
    )
    finding = check(repo, as_of=date(2026, 12, 13)).findings[0]
    assert finding.deprecation.id == "aws-sdk-javascript-v2-end-of-support"
    assert [(s.file, s.line, s.kind) for s in finding.sites] == [("package.json", 3, "dependency")]


def _kb_file(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "extra.toml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('provider = "stripe"\n\n[[deprecation]]\n' + body, encoding="utf-8")
    return path


@pytest.mark.parametrize(
    ("body", "message"),
    [
        (
            'id = "x-1"\ntitle = "t"\nkind = "shutdown"\nsymbols.pypi = ["stripe.X"]\n',
            "missing ['source']",
        ),
        (
            'id = "x-1"\ntitle = "t"\nkind = "gone"\nsource = "https://e"\nsymbols.pypi = ["a"]\n',
            "kind must be",
        ),
        (
            'id = "x-1"\ntitle = "t"\nkind = "shutdown"\nsource = "http://e"\nmodels = ["m"]\n',
            "https://",
        ),
        ('id = "x-1"\ntitle = "t"\nkind = "shutdown"\nsource = "https://e"\n', "needs symbols"),
        (
            'id = "x-1"\ntitle = "t"\nkind = "shutdown"\n'
            'source = "https://e"\nmodels = ["m"]\ncolour = 1\n',
            "unknown keys",
        ),
        (
            'id = "openai-assistants-api"\ntitle = "t"\nkind = "shutdown"\n'
            'source = "https://e"\nmodels = ["m"]\n',
            "already used",
        ),
    ],
)
def test_knowledge_base_errors_name_the_problem(tmp_path: Path, body: str, message: str):
    with pytest.raises(KnowledgeBaseError, match=re.escape(message)):
        load([_kb_file(tmp_path, body)])


def test_your_own_deprecations_with_kb(tmp_path: Path):
    kb = _kb_file(
        tmp_path / "kb",
        'id = "acme-charges-v1"\ntitle = "Charges v1 goes away"\nkind = "shutdown"\n'
        'source = "https://example.com/changelog"\nsunset = 2027-03-01\n'
        'symbols.pypi = ["stripe.Charge"]\n',
    )
    repo = _repo(tmp_path / "repo", {"pay.py": "import stripe\nstripe.Charge.create(amount=1)\n"})
    result = runner.invoke(app, ["check", str(repo), "--kb", str(kb), "--as-of", DAY, "--json"])
    assert result.exit_code == 0, result.output
    finding = json.loads(result.stdout)["findings"][0]
    assert (finding["id"], finding["bucket"], finding["days_left"]) == (
        "acme-charges-v1",
        "within 90 days",
        78,
    )


def test_cli_formats_and_fail_on(tmp_path: Path):
    repo = _repo(tmp_path, {"app.py": LEGACY})
    text = runner.invoke(app, ["check", str(repo), "--as-of", DAY])
    assert text.exit_code == 0
    assert "OVERDUE (3)" in text.output and "Replace with: The Responses API" in text.output
    assert "app.py:4  openai.OpenAI().beta.assistants.create" in text.output
    assert (
        runner.invoke(app, ["check", str(repo), "--as-of", DAY, "--fail-on", "overdue"]).exit_code
        == 1
    )
    assert (
        runner.invoke(
            app, ["check", str(repo), "--as-of", "2020-01-01", "--fail-on", "overdue"]
        ).exit_code
        == 0
    )

    sarif = json.loads(
        runner.invoke(app, ["check", str(repo), "--as-of", DAY, "-f", "sarif"]).stdout
    )
    run = sarif["runs"][0]
    assert sarif["version"] == "2.1.0" and run["tool"]["driver"]["name"] == "Deprecify"
    result = next(r for r in run["results"] if r["ruleId"] == "openai-assistants-api")
    assert result["level"] == "error"
    assert result["locations"][0]["physicalLocation"]["region"]["startLine"] == 4

    out = tmp_path / "out" / "report.md"
    written = runner.invoke(
        app, ["check", str(repo), "--as-of", DAY, "-f", "markdown", "-o", str(out)]
    )
    assert written.exit_code == 0 and out.read_text(encoding="utf-8").startswith(
        "## Deprecify check:"
    )


def test_cli_filters_and_errors(tmp_path: Path):
    repo = _repo(
        tmp_path, {"app.py": LEGACY, "a.ts": 'fetch("https://api.openai.com/v1/threads");\n'}
    )
    data = json.loads(
        runner.invoke(app, ["check", str(repo), "--as-of", DAY, "--json", "-e", "js"]).stdout
    )
    assert [f["id"] for f in data["findings"]] == ["openai-assistants-api"]
    assert runner.invoke(app, ["check", str(repo), "-e", "cobol"]).exit_code == 2
    assert runner.invoke(app, ["check", str(repo), "--as-of", "soon"]).exit_code == 2
    assert runner.invoke(app, ["check", str(repo), "--fail-on", "never"]).exit_code == 2
    excluded = runner.invoke(app, ["check", str(repo), "--as-of", DAY, "--json", "-x", "*.py"])
    assert [f["id"] for f in json.loads(excluded.stdout)["findings"]] == ["openai-assistants-api"]


def test_apis_and_deprecations_commands():
    apis = runner.invoke(app, ["apis", "--category", "payments"])
    assert apis.exit_code == 0 and "stripe" in apis.output and "openai" not in apis.output
    data = json.loads(runner.invoke(app, ["apis", "openai", "--format", "json"]).stdout)
    assert data[0]["changelog"] == "https://developers.openai.com/api/docs/deprecations"
    assert {p["ecosystem"] for p in data[0]["packages"]} == {"pypi", "npm", "maven"}
    listing = runner.invoke(app, ["deprecations", "--provider", "slack"])
    assert listing.exit_code == 0 and "slack-files-upload" in listing.output


def test_the_summary_agrees_with_its_count(tmp_path: Path):
    from deprecify.output.check_text import summary

    one = _repo(tmp_path / "one", {"app.py": "import openai\nopenai.ChatCompletion.create()\n"})
    report = check(one, as_of=date(2026, 12, 16))
    assert summary(report) == "1 deprecation affects this code: 1 overdue."
    report.findings *= 2
    assert summary(report).startswith("2 deprecations affect this code")

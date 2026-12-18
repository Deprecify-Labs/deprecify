"""HTML reports, version-aware findings and model IDs in configuration files."""

import json
from datetime import date
from pathlib import Path

import pytest
from typer.testing import CliRunner

from deprecify.cli import app
from deprecify.deprecations import KnowledgeBaseError, check, load
from deprecify.deprecations.versions import key, satisfies

runner = CliRunner()
DAY = "2026-12-13"
LEGACY = 'import openai\nopenai.ChatCompletion.create(model="gpt-4-32k", messages=[])\n'


def _repo(root: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    return root


def _kb(path: Path, extra: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        'provider = "stripe"\n\n[[deprecation]]\nid = "acme-charges"\nkind = "shutdown"\n'
        'title = "Charges <v1> & co go away"\nsource = "https://example.com/log"\n'
        'sunset = 2027-01-01\nsymbols.pypi = ["stripe.Charge"]\n' + extra,
        encoding="utf-8",
    )
    return path


def test_html_report_is_self_contained_and_escaped(tmp_path: Path):
    repo = _repo(tmp_path / "r", {"pay.py": "import stripe\nstripe.Charge.create(amount=1)\n"})
    kb = _kb(tmp_path / "kb.toml", "")
    html = runner.invoke(app, ["check", str(repo), "--kb", str(kb), "--as-of", DAY, "-f", "html"])
    assert html.exit_code == 0
    page = html.stdout
    assert page.startswith("<!DOCTYPE html>") and "<script" not in page and "http://" not in page
    assert "Charges &lt;v1&gt; &amp; co go away" in page and "<v1>" not in page
    assert 'href="https://example.com/log" rel="noopener noreferrer"' in page
    scan = runner.invoke(app, ["scan", str(repo), "-f", "html"])
    assert scan.exit_code == 0 and "stripe" in scan.stdout


@pytest.mark.parametrize(
    ("pin", "words"),
    [
        ("openai==0.28.1", "works with the version you pin, and breaks when you upgrade to 1.0.0"),
        ("openai==1.54.0", "removed in 1.0.0, so this code fails with the version you pin"),
    ],
)
def test_findings_say_what_a_removal_means_for_the_pinned_version(tmp_path, pin, words):
    repo = _repo(tmp_path, {"app.py": LEGACY, "requirements.txt": pin + "\n"})
    text = runner.invoke(app, ["check", str(repo), "--as-of", DAY]).stdout
    assert f"Your version: {pin.replace('==', ' ')} (requirements.txt): {words}" in text
    data = json.loads(runner.invoke(app, ["check", str(repo), "--as-of", DAY, "--json"]).stdout)
    finding = next(f for f in data["findings"] if f["id"] == "openai-python-v1-module-api")
    assert finding["pinned"]["pypi"]["version"] == pin.split("==")[1]


def test_a_range_is_not_a_pinned_version(tmp_path: Path):
    repo = _repo(tmp_path, {"app.py": LEGACY, "requirements.txt": "openai>=0.27\n"})
    finding = check(repo, as_of=date(2026, 12, 13)).findings[0]
    assert finding.pinned == {}


@pytest.mark.parametrize(
    ("pin", "kept"), [("stripe==7.0.0", False), ("stripe==1.5", True), ("", True)]
)
def test_versions_limit_an_entry_to_the_sdk_versions_it_is_about(tmp_path, pin, kept):
    kb = _kb(tmp_path / "kb.toml", 'versions.pypi = "<2.0"\n')
    repo = _repo(tmp_path / "r", {"p.py": "import stripe\nstripe.Charge.create()\n"})
    if pin:
        (repo / "requirements.txt").write_text(pin + "\n", encoding="utf-8")
    findings = check(repo, extra=[kb], as_of=date(2026, 12, 13)).findings
    assert any(f.deprecation.id == "acme-charges" for f in findings) is kept


def test_version_comparisons():
    assert key("1.0.0") == key("1.0") and key("v4.20.1") > key("4.3")
    assert key("1.0.0-rc1") < key("1.0.0") and key("2.0b1") < key("2.0")
    assert satisfies("0.28.1", ">=0.27, <1.0") and not satisfies("1.2", ">=0.27, <1.0")
    assert satisfies("unknown", "<1.0")  # can't tell: the entry still applies


@pytest.mark.parametrize(("extra", "message"), [
    ('removed_in.pypi = "latest"\n', "removed_in values"),
    ('versions.pypi = "~1.0"\n', "versions values"),
])  # fmt: skip
def test_bad_versions_are_rejected(tmp_path: Path, extra: str, message: str):
    with pytest.raises(KnowledgeBaseError, match=message):
        load([_kb(tmp_path / "kb.toml", extra)])


def test_model_ids_in_configuration_files(tmp_path: Path):
    files = {
        "app.py": "import openai\n",
        ".env.example": "OPENAI_MODEL=gpt-4-32k\n# OLD=gpt-4-0314\n",
        "config/settings.yaml": "llm:\n  model: claude-3-opus-20240229  # was gpt-4-0314\n",
        "src/main/resources/application.properties": "chat.model-name=gemini-2.0-flash\n",
        "data/models.json": '{"model": "gpt-4-0314"}\n',
        "tests/cassettes/run.yaml": "model: gpt-4-0314\n",
        ".github/ISSUE_TEMPLATE/bug.yml": "placeholder: e.g. gpt-4-0314\n",
        "pnpm-lock.yaml": "gpt-4-0314: 1\n",
    }
    report = check(_repo(tmp_path, files), as_of=date(2026, 12, 13))
    found = sorted((s.file, s.line, s.symbol) for f in report.findings for s in f.sites)
    assert found == [
        (".env.example", 1, "gpt-4-32k"),
        ("config/settings.yaml", 2, "claude-3-opus-20240229"),
        ("src/main/resources/application.properties", 1, "gemini-2.0-flash"),
    ]

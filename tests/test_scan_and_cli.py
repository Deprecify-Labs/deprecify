import json
import subprocess
import sys
from pathlib import Path

from typer.testing import CliRunner

from deprecify import __version__
from deprecify.cli import app
from deprecify.scanner import scan

runner = CliRunner()


def make_repo(root: Path) -> Path:
    (root / "app").mkdir()
    (root / "app" / "billing.py").write_text(
        "import stripe\n\ndef charge():\n    return stripe.Charge.create(amount=100)\n",
        encoding="utf-8",
    )
    (root / "app" / "broken.py").write_text("def oops(:\n", encoding="utf-8")
    (root / ".venv" / "lib").mkdir(parents=True)
    (root / ".venv" / "lib" / "ignored.py").write_text("import openai\n", encoding="utf-8")
    (root / "requirements.txt").write_text("stripe==7.0.0\n", encoding="utf-8")
    return root


def test_scan_finds_usage_and_skips_venv(tmp_path: Path):
    report = scan(make_repo(tmp_path))
    providers = [u.provider for u in report.apis]
    assert providers == ["stripe"]  # openai only appears inside .venv
    stripe = report.apis[0]
    assert stripe.declared is not None and stripe.declared.specifier == "==7.0.0"
    assert any(s.symbol == "stripe.Charge.create" for s in stripe.call_sites)
    assert report.files_scanned == 2
    assert len(report.errors) == 1 and "broken.py" in report.errors[0]


def test_cli_version():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.output


def test_python_dash_m_runs_the_cli():  # for when the `deprecify` command isn't on PATH
    result = subprocess.run(
        [sys.executable, "-m", "deprecify", "--version"],
        capture_output=True, text=True, encoding="utf-8", check=False,
    )  # fmt: skip
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"deprecify {__version__}"


def test_cli_scan_text_and_json(tmp_path: Path):
    repo = make_repo(tmp_path)
    text = runner.invoke(app, ["scan", str(repo)])
    assert text.exit_code == 0
    assert "stripe" in text.output and "billing.py:4" in text.output

    as_json = runner.invoke(app, ["scan", str(repo), "--json"])
    assert as_json.exit_code == 0
    data = json.loads(as_json.stdout)
    assert data["apis"][0]["provider"] == "stripe"


def test_cli_scan_missing_dir(tmp_path: Path):
    result = runner.invoke(app, ["scan", str(tmp_path / "nope")])
    assert result.exit_code == 2


def test_lockfile_pins_attach_only_to_apis_in_use(tmp_path: Path):
    (tmp_path / "app.py").write_text(
        "from openai import OpenAI\nOpenAI().models.list()\n", encoding="utf-8"
    )
    (tmp_path / "requirements.txt").write_text("openai>=1.0\n", encoding="utf-8")
    (tmp_path / "uv.lock").write_text(
        '[[package]]\nname = "openai"\nversion = "1.54.0"\n\n'
        '[[package]]\nname = "anthropic"\nversion = "0.40.0"\n',  # transitive, unused
        encoding="utf-8",
    )
    report = scan(tmp_path)
    assert [u.provider for u in report.apis] == ["openai"]
    openai = report.apis[0]
    assert openai.declared.specifier == ">=1.0"
    assert openai.locked.specifier == "==1.54.0" and openai.locked.source == "uv.lock"

    text = runner.invoke(app, ["scan", str(tmp_path)]).output
    assert "openai>=1.0 (requirements.txt), locked 1.54.0 (uv.lock)" in text
    assert "2 uses" in text  # OpenAI() and .models.list(); the import is not a use

    data = json.loads(runner.invoke(app, ["scan", str(tmp_path), "--json"]).stdout)
    kinds = [site["kind"] for site in data["apis"][0]["call_sites"]]
    assert kinds == ["import", "call", "call"]


def test_setup_py_is_scanned_as_code_and_read_as_manifest(tmp_path: Path):
    (tmp_path / "setup.py").write_text(
        "from setuptools import setup\nsetup(install_requires=['stripe==7.0.0'])\n",
        encoding="utf-8",
    )
    (tmp_path / "pay.py").write_text("import stripe\nstripe.Charge.create()\n", encoding="utf-8")
    report = scan(tmp_path)
    assert report.files_scanned == 2
    assert report.apis[0].declared.source == "setup.py"


def make_polyglot_repo(root: Path) -> Path:
    (root / "api").mkdir()
    (root / "api" / "chat.py").write_text(
        "from openai import OpenAI\nOpenAI().models.list()\n", encoding="utf-8"
    )
    (root / "requirements.txt").write_text("openai>=1.0\n", encoding="utf-8")
    (root / "uv.lock").write_text(
        '[[package]]\nname = "openai"\nversion = "1.54.0"\n', encoding="utf-8"
    )

    (root / "web" / "src").mkdir(parents=True)
    (root / "web" / "src" / "chat.ts").write_text(
        'import OpenAI from "openai";\nconst c = new OpenAI();\nc.chat.completions.create({});\n',
        encoding="utf-8",
    )
    (root / "web" / "src" / "types.d.ts").write_text(
        'import OpenAI from "openai";\n', encoding="utf-8"
    )
    (root / "web" / "src" / "vendor.min.js").write_text('require("stripe")\n', encoding="utf-8")
    (root / "web" / "node_modules" / "openai").mkdir(parents=True)
    (root / "web" / "node_modules" / "openai" / "index.js").write_text(
        'require("stripe")\n', encoding="utf-8"
    )
    (root / "web" / "package.json").write_text(
        '{"dependencies": {"openai": "^4.20.0"}}', encoding="utf-8"
    )
    (root / "web" / "package-lock.json").write_text(
        '{"lockfileVersion": 3, "packages": {"node_modules/openai": {"version": "4.20.1"}}}',
        encoding="utf-8",
    )

    java = root / "billing" / "src" / "main" / "java" / "Pay.java"
    java.parent.mkdir(parents=True)
    java.write_text(
        "import com.stripe.model.Charge;\n"
        'class Pay { void run() throws Exception { Charge.retrieve("ch_1"); } }\n',
        encoding="utf-8",
    )
    (root / "billing" / "target").mkdir()
    (root / "billing" / "target" / "Gen.java").write_text(
        "import com.openai.Foo;\n", encoding="utf-8"
    )
    (root / "billing" / "pom.xml").write_text(
        "<project><dependencies><dependency><groupId>com.stripe</groupId>"
        "<artifactId>stripe-java</artifactId><version>24.0.0</version>"
        "</dependency></dependencies></project>",
        encoding="utf-8",
    )
    return root


def test_polyglot_repo_keeps_ecosystems_apart(tmp_path: Path):
    report = scan(make_polyglot_repo(tmp_path))
    assert report.files_scanned == 3
    assert report.languages == {"Python": 1, "TypeScript": 1, "Java": 1}
    found = {(u.provider, u.ecosystem): u for u in report.apis}
    assert sorted(found) == [("openai", "npm"), ("openai", "pypi"), ("stripe", "maven")]

    py, npm, java = found["openai", "pypi"], found["openai", "npm"], found["stripe", "maven"]
    assert py.locked.source == "uv.lock" and npm.locked.source == "web/package-lock.json"
    assert npm.declared.specifier == "^4.20.0" and npm.locked.specifier == "==4.20.1"
    assert java.package == "com.stripe:stripe-java" and java.declared.specifier == "24.0.0"
    assert [s.symbol for s in npm.call_sites] == [
        'import "openai"',
        "new openai",
        "openai().chat.completions.create",
    ]
    assert java.call_sites[-1].symbol == "com.stripe.model.Charge.retrieve"


def test_cli_labels_languages(tmp_path: Path):
    repo = make_polyglot_repo(tmp_path)
    text = runner.invoke(app, ["scan", str(repo)]).output
    assert "Scanned 3 files (1 Java, 1 Python, 1 TypeScript)" in text
    assert "● openai (JS/TS)  [openai@^4.20.0 (web/package.json), locked 4.20.1" in text
    assert "● openai (Python)  [openai>=1.0 (requirements.txt), locked 1.54.0 (uv.lock)]" in text
    assert "● stripe (Java)  [com.stripe:stripe-java:24.0.0 (billing/pom.xml)]  1 use" in text

    data = json.loads(runner.invoke(app, ["scan", str(repo), "--json"]).stdout)
    assert data["languages"] == {"Python": 1, "TypeScript": 1, "Java": 1}
    assert [(a["provider"], a["ecosystem"]) for a in data["apis"]] == [
        ("openai", "npm"),
        ("openai", "pypi"),
        ("stripe", "maven"),
    ]


def test_byte_order_mark_and_coverage_test_folders(tmp_path: Path):
    """Found by the benchmark: BOM files failed to parse, and tests/coverage was skipped."""
    (tmp_path / "tests" / "coverage").mkdir(parents=True)
    (tmp_path / "tests" / "coverage" / "test_x.py").write_text(
        "import stripe\nstripe.Charge.create()\n", encoding="utf-8"
    )
    (tmp_path / "bom.py").write_bytes(b"\xef\xbb\xbfimport openai\nopenai.models.list()\n")
    (tmp_path / "package.json").write_bytes(b'\xef\xbb\xbf{"dependencies": {"stripe": "^14.0.0"}}')
    (tmp_path / "coverage" / "lcov-report").mkdir(parents=True)
    (tmp_path / "coverage" / "lcov-report" / "x.js").write_text(
        'require("openai")\n', encoding="utf-8"
    )
    report = scan(tmp_path)
    assert report.errors == []
    found = {(u.provider, u.ecosystem): u for u in report.apis}
    assert sorted(found) == [("openai", "pypi"), ("stripe", "npm"), ("stripe", "pypi")]
    assert found["stripe", "npm"].declared.specifier == "^14.0.0"


def test_java_packages_the_repo_declares_are_not_sdks(tmp_path: Path):
    """Found by the benchmark: langchain4j-examples puts its own code in dev.langchain4j."""
    own = tmp_path / "src" / "dev" / "langchain4j" / "example"
    own.mkdir(parents=True)
    (own / "Util.java").write_text(
        "package dev.langchain4j.example;\npublic class Util {}\n", encoding="utf-8"
    )
    (own / "App.java").write_text(
        "package dev.langchain4j.example.app;\n"
        "import dev.langchain4j.example.Util;\n"
        "import dev.langchain4j.data.segment.TextSegment;\n"
        'class App { void f() { Util.go(); TextSegment.from("x"); } }\n',
        encoding="utf-8",
    )
    [usage] = scan(tmp_path).apis
    assert [s.symbol for s in usage.call_sites] == [
        "import dev.langchain4j.data.segment.TextSegment",
        "dev.langchain4j.data.segment.TextSegment.from",
    ]


def test_a_stray_package_declaration_does_not_hide_an_sdk(tmp_path: Path):
    """Found by the benchmark: one `package com.twilio;` file hid every Twilio call."""
    (tmp_path / "Snippet.java").write_text(
        "package com.twilio;\nclass Snippet {}\n", encoding="utf-8"
    )
    (tmp_path / "Send.java").write_text(
        "import com.twilio.Twilio;\nclass Send { void f() { Twilio.init(a, b); } }\n",
        encoding="utf-8",
    )
    [usage] = scan(tmp_path).apis
    assert [s.symbol for s in usage.call_sites][-1] == "com.twilio.Twilio.init"

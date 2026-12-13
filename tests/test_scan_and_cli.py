import json
from pathlib import Path

from typer.testing import CliRunner

from deprecify import __version__
from deprecify.cli import app
from deprecify.scanner import scan

runner = CliRunner()


def make_repo(root: Path) -> Path:
    (root / "app").mkdir()
    (root / "app" / "billing.py").write_text(
        "import stripe\n\ndef charge():\n    return stripe.Charge.create(amount=100)\n"
    )
    (root / "app" / "broken.py").write_text("def oops(:\n")
    (root / ".venv" / "lib").mkdir(parents=True)
    (root / ".venv" / "lib" / "ignored.py").write_text("import openai\n")
    (root / "requirements.txt").write_text("stripe==7.0.0\n")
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

"""How old a copy's deprecation data is, and what check says about it."""

from datetime import date
from pathlib import Path

from typer.testing import CliRunner

from deprecify.assistants import tools
from deprecify.cli import app
from deprecify.deprecations import freshness

runner = CliRunner()


def test_a_copy_from_the_repository_says_nothing(monkeypatch):
    monkeypatch.setattr(freshness.resources, "files", lambda _pkg: Path("/nowhere"))
    assert freshness.released() is None
    assert freshness.stale_note() is None


def test_a_release_says_when_its_data_is_from(tmp_path, monkeypatch):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "RELEASED").write_text("2026-12-18\n", encoding="utf-8")
    monkeypatch.setattr(freshness.resources, "files", lambda _pkg: tmp_path)
    assert freshness.released() == date(2026, 12, 18)


def test_a_month_old_copy_suggests_an_upgrade():
    when = date(2026, 12, 18)
    assert freshness.stale_note(date(2027, 1, 17), when) is None  # 30 days: still fine
    note = freshness.stale_note(date(2027, 2, 1), when)
    assert note.startswith("This copy's deprecation data is from 18 Dec 2026, 45 days ago.")
    assert "pipx upgrade deprecify" in note


def test_check_and_the_assistant_tool_show_it(tmp_path, monkeypatch):
    monkeypatch.setattr(freshness, "released", lambda: date(2026, 1, 1))
    for module in (
        "deprecify.output.check_text",
        "deprecify.output.check_json",
        "deprecify.assistants.tools",
    ):
        monkeypatch.setattr(f"{module}.released", lambda: date(2026, 1, 1))
    (tmp_path / "app.py").write_text(
        "import openai\nopenai.ChatCompletion.create()\n", encoding="utf-8"
    )
    text = runner.invoke(app, ["check", str(tmp_path)]).output
    assert "deprecations (data from 01 Jan 2026), as of" in text
    assert "This copy's deprecation data is from 01 Jan 2026" in text
    data = runner.invoke(app, ["check", str(tmp_path), "--json"]).output
    assert '"data_from": "2026-01-01"' in data
    assert tools.is_retired("gpt-4o")["data_from"] == "2026-01-01"

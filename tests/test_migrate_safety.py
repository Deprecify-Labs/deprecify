"""`migrate --apply` leaves a repository whole: every change written, or none.

A migration is usually several files that only work together, such as code moved to a new
SDK and the requirement that installs it. So a file edited or removed since Deprecify read
it stops the whole write, and a write that fails partway puts back what it had written.
Symbolic links are never written through. And whatever a recipe can't convert, it leaves
as it was: its output always parses.
"""

from __future__ import annotations

import ast
import os
import shutil
from pathlib import Path

import pytest
from tree_sitter import Parser
from typer.testing import CliRunner

from deprecify import textfile
from deprecify.cli import app
from deprecify.migrate import RECIPES, WriteError, apply, migrate
from deprecify.migrate.model import Note
from deprecify.migrate.recipes.treeedits import Edit, TreeRecipe
from deprecify.scanner.java import JAVA as JAVA_LANGUAGE

FIXTURES = Path(__file__).parent / "recipes"
APP = (
    "import openai\n\n\ndef ask():\n"
    '    return openai.ChatCompletion.create(model="m", messages=[])\n'
)


def _repo(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    (path / "app.py").write_bytes(APP.encode())
    (path / "requirements.txt").write_bytes(b"openai==0.28.1\n")
    return path


def _files(path: Path) -> dict[str, bytes]:
    return {p.name: p.read_bytes() for p in sorted(path.iterdir()) if p.is_file()}


def test_a_file_edited_since_it_was_read_stops_the_whole_write(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    report = migrate(repo, ["openai-python-v1"])
    assert {c.file for c in report.changes} == {"app.py", "requirements.txt"}
    (repo / "app.py").write_bytes(APP.encode() + b"# someone's edit\n")
    before = _files(repo)
    apply(report)
    assert report.skipped == ["app.py"] and report.written == []
    assert _files(repo) == before  # requirements.txt wasn't moved to openai 1.x on its own


def test_a_file_removed_since_it_was_read_stops_the_whole_write(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    report = migrate(repo, ["openai-python-v1"])
    (repo / "app.py").unlink()
    apply(report)
    assert report.skipped == ["app.py"] and report.written == []
    assert (repo / "requirements.txt").read_bytes() == b"openai==0.28.1\n"


def test_a_write_that_fails_halfway_puts_back_what_it_wrote(tmp_path, monkeypatch) -> None:
    repo = _repo(tmp_path)
    report = migrate(repo, ["openai-python-v1"])
    before = _files(repo)
    write, calls = textfile.write, []

    def failing(path: Path, text: str, like: bytes) -> None:
        calls.append(path.name)
        if len(calls) == 2:
            path.write_bytes(b"half")  # a full disk stops partway through a file
            raise OSError(28, "No space left on device")
        write(path, text, like)

    monkeypatch.setattr(textfile, "write", failing)
    with pytest.raises(WriteError, match="No space left on device.*Nothing was changed"):
        apply(report)
    assert _files(repo) == before and report.written == []


def test_ctrl_c_while_writing_puts_back_what_it_wrote(tmp_path, monkeypatch) -> None:
    repo = _repo(tmp_path)
    report = migrate(repo, ["openai-python-v1"])
    before = _files(repo)
    write, calls = textfile.write, []

    def interrupted(path: Path, text: str, like: bytes) -> None:
        calls.append(path)
        if len(calls) == 2:
            raise KeyboardInterrupt
        write(path, text, like)

    monkeypatch.setattr(textfile, "write", interrupted)
    with pytest.raises(KeyboardInterrupt):
        apply(report)
    assert _files(repo) == before


def test_the_command_says_nothing_was_written(tmp_path, monkeypatch) -> None:
    repo = _repo(tmp_path)

    def full(path: Path, text: str, like: bytes) -> None:
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(textfile, "write", full)
    result = CliRunner().invoke(app, ["migrate", str(repo), "-r", "openai-python-v1", "--apply"])
    assert result.exit_code == 2 and "Nothing was changed" in result.output
    assert "Traceback" not in result.output


@pytest.mark.skipif(os.name == "nt", reason="symbolic links need extra rights on Windows")
def test_a_symbolic_link_is_never_written_through(tmp_path: Path) -> None:
    outside = tmp_path / "outside.py"
    outside.write_bytes(APP.encode())
    repo = _repo(tmp_path / "repo")
    (repo / "app.py").unlink()
    (repo / "app.py").symlink_to(outside)
    report = apply(migrate(repo, ["openai-python-v1"]))
    assert outside.read_bytes() == APP.encode()  # outside the repository: untouched
    assert "app.py" not in {c.file for c in report.changes}
    assert any(n.file == "app.py" and "symbolic link" in n.message for n in report.notes)


def test_a_file_that_does_not_parse_is_left_alone_and_said(tmp_path: Path) -> None:
    """Never "nothing to do" about a file nobody could read."""
    repo = _repo(tmp_path)
    (repo / "app.py").write_bytes(APP.encode() + b"def broken(:\n")
    report = migrate(repo, ["openai-python-v1"])
    assert "app.py" not in {c.file for c in report.changes}
    assert report.unread == ["app.py: doesn't parse (line 6: invalid syntax)"]
    for command in (["migrate", str(repo)], ["check", str(repo)]):
        said = CliRunner().invoke(app, command).output
        assert "1 file could not be read, so nothing in them was checked" in said, command
        assert "app.py: doesn't parse" in said


def test_libcst_recipes_skip_a_file_they_cannot_parse() -> None:
    recipe = next(r for r in RECIPES if r.id == "openai-python-v1")
    text = APP + "match = (\n"
    after, notes = recipe.rewrite(text, "app.py", [], None)
    assert after == text and "can't parse" in notes[0].message


def test_a_rewrite_that_would_not_parse_is_dropped() -> None:
    class Breaks(TreeRecipe):
        id = "breaks"

        def language(self, file):
            return JAVA_LANGUAGE

        def edits(self, root, file, sites, kb):
            return [Edit(0, 0, "class {")], [Note(file, 1, self.id, "tried")]

    text = "class A {}\n"
    after, notes = Breaks().rewrite(text, "A.java", [], None)
    assert after == text and "didn't parse" in notes[-1].message


CASES = sorted(p for p in FIXTURES.glob("*/*") if (p / "before").is_dir())


@pytest.mark.parametrize("case", CASES, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_every_recipe_leaves_code_that_parses(case: Path, tmp_path: Path) -> None:
    work = tmp_path / "repo"
    shutil.copytree(case / "before", work)
    recipe = next(r for r in RECIPES if r.id == case.parent.name)
    for change in migrate(work, [recipe.id]).changes:
        if change.file.endswith(".py"):
            ast.parse(change.after, change.file)
        elif change.file.endswith(recipe.suffixes) and isinstance(recipe, TreeRecipe):
            language = recipe.language(change.file)
            if language is not None:
                tree = Parser(language).parse(change.after.encode("utf-8"))
                assert not tree.root_node.has_error, change.file

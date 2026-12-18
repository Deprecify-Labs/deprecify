"""The message for a missing extra: the copy that's running, and the command that fixes it."""

import sys
import tomllib
from pathlib import Path

import pytest

from deprecify import extras


@pytest.fixture
def copy(tmp_path, monkeypatch):
    """Pretend Deprecify runs from an environment with these marker files and packages."""

    def make(*markers, folder="env", has=(), python="/env/bin/python"):
        prefix = tmp_path / folder
        prefix.mkdir(parents=True)
        for marker in markers:
            (prefix / marker).touch()
        monkeypatch.setattr(sys, "prefix", str(prefix))
        monkeypatch.setattr(sys, "executable", python)
        monkeypatch.setattr(extras, "find_spec", lambda name: name if name in has else None)
        return prefix

    return make


def test_every_extra_in_pyproject_is_known():
    project = tomllib.loads(
        (Path(__file__).parent.parent / "pyproject.toml").read_text(encoding="utf-8")
    )
    declared = project["project"]["optional-dependencies"]
    assert {name: len(needs) for name, needs in declared.items()} == {
        name: len(modules) for name, modules in extras.EXTRAS.items()
    }


def test_uv_and_pipx_keep_the_extras_already_there(copy):
    copy("uv-receipt.toml", folder="uv", has=("starlette", "uvicorn"))
    assert extras.command("ai") == 'uv tool install "deprecify[ui,ai]"'
    copy("pipx_metadata.json", folder="pipx", has=("mcp",))
    assert extras.command("ui") == 'pipx install --force "deprecify[ui,mcp]"'


def test_pip_installs_into_the_python_that_is_running(copy):
    copy(folder="a", has=("pip", "starlette", "uvicorn"))
    assert extras.command("ai") == '/env/bin/python -m pip install "deprecify[ai]"'
    copy(folder="b", has=("pip",), python="/my env/bin/python")
    assert extras.command("ui") == '"/my env/bin/python" -m pip install "deprecify[ui]"'
    copy(folder="c")  # made with `uv venv`: no pip in it
    assert extras.command("ui") == 'uv pip install --python /env/bin/python "deprecify[ui]"'
    assert "(installed with uv pip)" in extras.missing("the dashboard", "ui")


def test_uvx(copy):
    copy(folder="archive-v0/abc")
    assert extras.command("mcp") == 'uvx --from "deprecify[mcp]" deprecify'
    assert "(run with uvx)" in extras.missing("the MCP server", "mcp")


def test_the_message_names_the_copy_that_is_running(copy):
    prefix = copy("uv-receipt.toml")
    text = extras.missing("the dashboard", "ui", ImportError("No module named 'starlette'"))
    assert f"  {prefix} (installed with uv)\n" in text
    assert text.endswith('Add it with:\n  uv tool install "deprecify[ui]"')


def test_an_extra_that_is_there_but_broken_is_not_called_missing(copy):
    copy(has=("starlette", "uvicorn"))
    text = extras.missing("the dashboard", "ui", ImportError("bad wheel"))
    assert "couldn't start: bad wheel" in text and "install" not in text

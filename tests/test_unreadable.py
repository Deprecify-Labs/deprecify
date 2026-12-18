"""Files and folders the scan can't read are named, with a reason a person can act on.

Never "nothing found" about code that wasn't read: each unreadable file or folder is listed
with why, in words rather than a Python exception's name.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from deprecify.scanner import scan
from deprecify.scanner.manifests.readers import read_manifests
from deprecify.scanner.unread import why

POSIX = pytest.mark.skipif(os.name == "nt" or os.geteuid() == 0, reason="POSIX permissions")


def _errors(root: Path) -> dict[str, str]:
    return dict(error.split(": ", 1) for error in scan(root).errors)


def test_each_unreadable_file_is_named_with_a_plain_reason(tmp_path: Path) -> None:
    (tmp_path / "syntax.py").write_bytes(b"import openai\ndef broken(:\n")
    (tmp_path / "latin1.py").write_bytes(b"# na\xefve\nimport openai\n")  # Latin-1
    (tmp_path / "binary.py").write_bytes(b"\x00\x01\xff\xfe")
    (tmp_path / "huge.py").write_bytes(b"x = 1\n" * 400_000)
    (tmp_path / "good.py").write_bytes(b"import openai\n")
    assert _errors(tmp_path) == {
        "binary.py": "isn't UTF-8 text",
        "huge.py": "skipped, larger than 2 MB (likely generated)",
        "latin1.py": "isn't UTF-8 text",
        "syntax.py": "doesn't parse (line 2: invalid syntax)",
    }


@POSIX
def test_a_file_and_a_folder_without_read_permission_are_named(tmp_path: Path) -> None:
    (tmp_path / "locked.py").write_bytes(b"import openai\n")
    (tmp_path / "web").mkdir()
    (tmp_path / "web" / "app.js").write_bytes(b'require("openai");\n')
    (tmp_path / "locked.py").chmod(0)
    (tmp_path / "web").chmod(0)
    try:
        assert _errors(tmp_path) == {
            "locked.py": "no permission to read it",
            "web/": "no permission to read it",  # not skipped without a word
        }
    finally:
        (tmp_path / "web").chmod(0o755)


@POSIX
def test_a_link_to_nothing_is_named(tmp_path: Path) -> None:
    (tmp_path / "gone.py").symlink_to(tmp_path / "nowhere.py")
    assert _errors(tmp_path) == {
        "gone.py": "a link to a file that isn't there, or removed during the scan"
    }


def test_broken_manifests_say_what_is_wrong(tmp_path: Path) -> None:
    files = {
        "package.json": '{"dependencies": {"openai": "^3.0.0"',
        "pyproject.toml": "[project\n",
        "pom.xml": "<project><dependencies>",
    }
    for name, text in files.items():
        (tmp_path / name).write_bytes(text.encode())
    _deps, errors = read_manifests(tmp_path, [tmp_path / name for name in files])
    said = dict(error.split(": ", 1) for error in errors)
    assert said["package.json"].startswith("isn't valid JSON (line 1:")
    assert said["pyproject.toml"].startswith("isn't valid TOML")
    assert said["pom.xml"].startswith("isn't valid XML")


def test_an_unexpected_error_still_names_itself() -> None:
    assert why(json.JSONDecodeError("Expecting value", "x", 0)).startswith("isn't valid JSON")
    assert why(LookupError("odd")) == "LookupError: odd"

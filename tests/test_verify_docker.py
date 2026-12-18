"""`--verify` for real: Docker, pinned images, pip installs, pytest and coverage, end to end.

Opt in with DEPRECIFY_DOCKER_TESTS=1 (and Docker running): it pulls an image and installs
packages, so it doesn't run on every pull request.

    DEPRECIFY_DOCKER_TESTS=1 uv run pytest tests/test_verify_docker.py
"""

import os
from pathlib import Path

import pytest

from deprecify.migrate import migrate
from deprecify.verify import VERIFIED, Docker, verify

pytestmark = pytest.mark.skipif(
    not os.environ.get("DEPRECIFY_DOCKER_TESTS") or not Docker.available(),
    reason="set DEPRECIFY_DOCKER_TESTS=1, with Docker running",
)
APP = """import openai


def show(response):
    return response["choices"][0]["message"]["content"]


def ask(prompt):
    return show(openai.ChatCompletion.create(model="gpt-4o", messages=[]))
"""
TEST = """from unittest.mock import patch

import openai

import app


def test_ask():
    fake = openai.openai_object.OpenAIObject.construct_from(
        {"choices": [{"message": {"content": "hi"}}]}
    )
    with patch("openai.ChatCompletion.create", return_value=fake):
        assert app.ask("x") == "hi"
"""


def _repo(root: Path, app: str) -> Path:
    (root / "tests").mkdir(parents=True)
    (root / "app.py").write_text(app, encoding="utf-8")
    (root / "tests" / "test_app.py").write_text(TEST, encoding="utf-8")
    (root / "requirements.txt").write_text("openai==0.28.1\npytest\n", encoding="utf-8")
    return root


def test_a_migration_that_breaks_a_test_is_caught(tmp_path):
    """`show()` reads the response as a dict, which 1.x objects aren't: the recipe can't see
    that, but the project's test does, so nothing is kept."""
    sandbox = Docker(Path.home() / ".cache" / "deprecify" / "uv")
    result = verify(migrate(_repo(tmp_path, APP), ["openai-python-v1"]), sandbox)
    assert result.broken == {"openai-python-v1": {"tests.test_app::test_ask"}}
    assert result.kept.changes == [] and result.labels == []


def test_a_good_migration_is_verified(tmp_path):
    """Read on the call itself, the response is something the recipe can convert."""
    good = "import openai\n\n\ndef ask(prompt):\n" + (
        '    resp = openai.ChatCompletion.create(model="gpt-4o", messages=[])\n'
        '    return resp["choices"][0]["message"]["content"]\n'
    )
    sandbox = Docker(Path.home() / ".cache" / "deprecify" / "uv")
    result = verify(migrate(_repo(tmp_path, good), ["openai-python-v1"]), sandbox)
    assert not result.broken and result.after.outcomes == {"tests.test_app::test_ask": "passed"}
    assert [item.label for item in result.labels] == [VERIFIED, VERIFIED, VERIFIED]

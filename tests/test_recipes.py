"""`deprecify migrate`: every recipe against its before/after fixtures in tests/recipes/.

Each fixture is a small repository. The test copies `before/`, runs the recipe through
`migrate()` and `apply()`, and expects each file to match `after/` (or to be unchanged
when `after/` has no copy), and the notes to match `notes.txt`.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from deprecify.deprecations import load
from deprecify.migrate import RECIPES, apply, migrate
from deprecify.verify.sandbox import TEXT

FIXTURES = Path(__file__).parent / "recipes"
CASES = sorted(p for p in FIXTURES.glob("*/*") if (p / "before").is_dir())


def _run(case: Path, work: Path):
    shutil.copytree(case / "before", work)
    return apply(migrate(work, [case.parent.name]))


@pytest.mark.parametrize("case", CASES, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_recipe_matches_its_fixture(case, tmp_path):
    work = tmp_path / "repo"
    report = _run(case, work)
    for path in sorted(p for p in (case / "before").rglob("*") if p.is_file()):
        rel = path.relative_to(case / "before")
        expected = case / "after" / rel if (case / "after" / rel).exists() else path
        assert (work / rel).read_text(encoding="utf-8") == expected.read_text(encoding="utf-8"), rel
    notes = "".join(f"{n.file}:{n.line}: {n.message}\n" for n in
                    sorted(report.notes, key=lambda n: (n.file, n.line, n.message)))  # fmt: skip
    assert notes == (case / "notes.txt").read_text(encoding="utf-8")
    assert not report.skipped


def test_every_recipe_has_fixtures_and_known_entries():
    ids = {entry.id for entry in load().entries}
    tested = {case.parent.name for case in CASES}
    for recipe in RECIPES:
        assert recipe.id in tested, f"{recipe.id} has no fixture in tests/recipes/"
        assert set(recipe.entries) <= ids, f"{recipe.id} names an unknown entry"


def test_migrated_openai_app_passes_its_tests_on_openai_1(tmp_path):
    """The chat app's own tests, migrated, run against the real openai 1.x with no key."""
    work = tmp_path / "repo"
    _run(FIXTURES / "openai-python-v1" / "chat-app", work)
    env = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"],
        cwd=work, env={**env, "PYTHONPATH": str(work)}, capture_output=True, **TEXT
    )  # fmt: skip
    assert result.returncode == 0, result.stdout + result.stderr
    assert "4 passed" in result.stdout

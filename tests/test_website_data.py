"""The website's numbers and timeline come from the code, not from memory."""

import importlib.util
import re
from pathlib import Path

from deprecify.deprecations import load
from deprecify.migrate import RECIPES

ROOT = Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("website_data", ROOT / "tools" / "website_data.py")
website_data = importlib.util.module_from_spec(spec)
spec.loader.exec_module(website_data)


def test_the_timeline_matches_the_knowledge_base():
    assert website_data.OUTPUT.read_text(encoding="utf-8") == website_data.deadlines(), (
        "run: uv run python tools/website_data.py"
    )


def test_the_numbers_on_the_site_are_the_real_ones():
    config = (ROOT / "website" / "src" / "config.ts").read_text(encoding="utf-8")
    shown = {name: int(value) for name, value in re.findall(r"(\w+): (\d+),", config)}
    known = load()
    assert shown["deprecations"] == len(known.entries)
    assert shown["kbProviders"] == len({entry.provider for entry in known.entries})
    assert shown["retiredModels"] == len(known.models)
    assert shown["recipes"] == len(RECIPES)


def test_the_calls_on_the_tower_are_in_the_knowledge_base():
    """Each block that changes has a date, and it is one the knowledge base gives."""
    blocks = (ROOT / "website" / "src" / "three" / "blocks.ts").read_text(encoding="utf-8")
    dates = re.findall(r"date: '([\d-]+)'", blocks)
    known = {entry.sunset.isoformat() for entry in load().entries if entry.sunset}
    assert len(dates) == 6 and set(dates) <= known


def test_the_before_and_after_code_is_from_the_recipes_fixtures():
    source = (ROOT / "website" / "src" / "content" / "recipes.ts").read_text(encoding="utf-8")
    demos = re.findall(r"fixture: '([^']+)',\n    lines: \[\n(.*?)\n    \],", source, re.S)
    assert len(demos) == 6
    for fixture, body in demos:
        text = {
            side: "\n".join(
                path.read_text(encoding="utf-8")
                for path in (ROOT / "tests" / "recipes" / fixture / side).rglob("*")
                if path.is_file()
            )
            for side in ("before", "after")
        }
        for before, after in re.findall(r"^      \['(.*?)', (?:null|'(.*)')\],$", body, re.M):
            assert before.strip() in text["before"], before
            assert (after or before).strip() in text["after"], after or before

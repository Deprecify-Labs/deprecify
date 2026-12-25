"""tools/explore.py: where a place sits, and the card each report gets on the Explore page."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from deprecify.audit.parts import part

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import explore  # noqa: E402


@pytest.mark.parametrize(
    ("path", "area"),
    [
        ("mem0/llms/base.py", "code"),
        ("src/latest.py", "code"),
        ("src/attestation.py", "code"),
        ("tests/test_client.py", "tests"),
        ("python/packages/autogen-ext/tests/test_x.py", "tests"),
        ("src/client.test.ts", "tests"),
        ("pkg/store_test.go", "tests"),
        ("integrations/vercel-ai-sdk/config/test-config.ts", "tests"),
        ("examples/chat.py", "examples"),
        ("sample_apps/movies/src/a.ts", "examples"),
        ("docs/guide/setup.py", "docs"),
        ("integration_tests/conftest.py", "tests"),
        ("pkg/conftest.py", "tests"),
        ("anthropic-examples/src/main/java/AnthropicChatModelTest.java", "tests"),
        ("src/main/java/app/Latest.java", "code"),
    ],
)
def test_area(path, area):
    assert part(path) == area


def test_summary_counts_deadlines_and_own_code():
    def at(*areas):
        site = {"file": "x.py", "line": 1, "symbol": "gpt-4o", "kind": "literal"}
        return [{**site, "area": a} for a in areas]

    report = {
        "repo": "acme/bot", "about": "A bot", "archived": False, "commit": "abc",
        "committed": "2026-12-01", "scanned": "2026-12-18", "files_scanned": 3,
        "languages": {"Python": 3},
        "findings": [
            {"bucket": "overdue", "sunset": "2026-01-01", "sites": at("tests")},
            {"bucket": "within 30 days", "sunset": "2027-01-14", "sites": at("code")},
            {"bucket": "later", "sunset": "2027-04-01", "sites": at("code", "docs")},
        ],
    }  # fmt: skip
    card = explore.summary(report)
    assert card["slug"] == "acme--bot"
    assert card["deprecations"] == 3 and card["in_code"] == 2
    assert card["buckets"] == {"overdue": 1, "within 30 days": 1, "later": 1}
    assert card["places"] == {"tests": 1, "code": 2, "docs": 1}
    assert card["next"] == "2027-01-14"

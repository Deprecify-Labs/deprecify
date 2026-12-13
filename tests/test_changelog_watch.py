"""The changelog watcher: facts from a page, what counts as news, and a full run offline."""

import json
from pathlib import Path

from tools.changelog_watch import watch
from tools.changelog_watch.facts import facts, text_of

PAGE = """<html><head><style>.x{}</style><script>var d = "2031-01-01";</script></head><body>
<h1>Deprecations</h1>
<p>On August 26th, 2025 we announced the Assistants API (<code>/v1/assistants</code>)
shuts down on 26 Aug 2026. Use gpt-6-luna instead of gpt-4o-2024-08-06.</p>
<p>SDK v12.1.0 and node.js 22.1 are unrelated. Published 2026-12-01.</p>
</body></html>"""


def test_facts_are_dates_model_ids_and_paths():
    text = text_of(PAGE)
    assert "2031" not in text  # scripts and styles are not page text
    assert facts(text) == [
        "date:2025-08-26",
        "date:2026-08-26",
        "date:2026-12-01",
        "id:gpt-4o-2024-08-06",
        "id:gpt-6-luna",
        "path:/v1/assistants",
    ]


def test_only_new_ids_paths_and_dates_to_come_are_news():
    added, removed = watch.compare(["id:a-1", "date:2026-01-01"], ["id:a-1", "id:b-2"])
    assert (added, removed) == (["id:b-2"], ["date:2026-01-01"])
    news = watch.relevant(["date:2026-12-01", "date:2027-01-14", "id:b-2"], "2026-12-13")
    assert news == ["date:2027-01-14", "id:b-2"]


def test_a_run_writes_facts_and_reports_only_news(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(watch, "fetch", lambda url: PAGE)
    state, report = tmp_path / "facts", tmp_path / "report.md"
    args = ["--state", str(state), "--report", str(report), "--only", "anthropic"]
    assert watch.main(args) == 0
    saved = json.loads((state / "anthropic.json").read_text())
    assert saved["url"].startswith("https://") and "id:gpt-6-luna" in saved["facts"]
    assert "id:gpt-6-luna" in report.read_text()

    assert watch.main(args) == 0  # nothing changed on the page
    assert "Nothing new since the last run." in report.read_text()


def test_empty_and_unreachable_pages_are_listed(tmp_path: Path, monkeypatch):
    report = tmp_path / "report.md"
    args = ["--state", str(tmp_path), "--report", str(report)]

    monkeypatch.setattr(watch, "fetch", lambda url: "<html><body>Loading…</body></html>")
    watch.main([*args, "--only", "anthropic"])
    assert "## Pages with no facts" in report.read_text()

    def refuse(url):
        raise OSError("HTTP Error 403: Forbidden")

    monkeypatch.setattr(watch, "fetch", refuse)
    watch.main([*args, "--only", "anthropic"])
    assert "403" in report.read_text()

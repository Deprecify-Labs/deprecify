"""The changelog watcher: facts from a page, what counts as news, and a full run offline."""

import json
import urllib.error
from email.message import Message
from pathlib import Path

import pytest

from tools.changelog_watch import drafts, watch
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
    saved = json.loads((state / "anthropic.json").read_text(encoding="utf-8"))
    assert saved["url"].startswith("https://") and "id:gpt-6-luna" in saved["facts"]
    assert "id:gpt-6-luna" in report.read_text(encoding="utf-8")

    assert watch.main(args) == 0  # nothing changed on the page
    assert "Nothing new since the last run." in report.read_text(encoding="utf-8")


def test_empty_and_unreachable_pages_are_listed_as_broken(tmp_path: Path, monkeypatch):
    report, broken = tmp_path / "report.md", tmp_path / "broken.md"
    args = ["--state", str(tmp_path), "--report", str(report), "--broken", str(broken)]

    monkeypatch.setattr(watch, "fetch", lambda url: "<html><body>Loading…</body></html>")
    watch.main([*args, "--only", "anthropic"])
    assert "## Pages that couldn't be read" in report.read_text(encoding="utf-8")
    assert "has no dates, model IDs or paths" in broken.read_text(encoding="utf-8")

    def refuse(url):
        raise OSError("HTTP Error 403: Forbidden")

    monkeypatch.setattr(watch, "fetch", refuse)
    watch.main([*args, "--only", "anthropic"])
    assert "403" in report.read_text(encoding="utf-8") and "403" in broken.read_text(
        encoding="utf-8"
    )

    monkeypatch.setattr(watch, "fetch", lambda url: PAGE)
    watch.main([*args, "--only", "anthropic"])
    assert broken.read_text(encoding="utf-8") == ""  # fixed: the workflow closes its issue


def test_providers_sharing_a_page_are_read_once_and_reported_together(tmp_path, monkeypatch):
    read = []
    monkeypatch.setattr(watch, "fetch", lambda url: read.append(url) or PAGE)
    report = tmp_path / "report.md"
    watch.main(["--state", str(tmp_path), "--report", str(report), "--only", "google-gen"])
    assert read == ["https://ai.google.dev/gemini-api/docs/deprecations.md.txt"]
    text = report.read_text(encoding="utf-8")
    assert "(`google-genai`), " in text and "(`google-generativeai`)" in text
    assert "read from <https://ai.google.dev/gemini-api/docs/deprecations.md.txt>" in text
    assert {p.name for p in tmp_path.glob("*.json")} == {
        "google-genai.json",
        "google-generativeai.json",
    }


def test_pages_checked_by_hand_are_not_read(tmp_path, monkeypatch):
    monkeypatch.setattr(watch, "fetch", lambda url: pytest.fail(f"read {url}"))
    report = tmp_path / "report.md"
    watch.main(["--state", str(tmp_path), "--report", str(report), "--only", "adyen"])
    assert "## Checked by hand" in report.read_text(
        encoding="utf-8"
    ) and "adyen" in report.read_text(encoding="utf-8")


def test_news_comes_with_a_drafted_entry_and_the_sentence_it_came_from():
    text = watch.readable(PAGE)
    [block] = drafts.draft(
        "openai",
        "https://example.com/deprecations",
        text,
        ["date:2026-08-26", "id:gpt-4o-2024-08-06"],
    )
    assert "sunset = 2026-08-26" in block and 'source = "https://example.com/deprecations"' in block
    assert "shuts down on 26 Aug 2026" in block  # the sentence, quoted
    assert drafts.draft("openai", "x", text, ["id:gpt-6-luna"]) == []  # no new date, no draft
    model = drafts.draft(
        "openai", "x", "gpt-5-old shuts down on 2027-03-01.", ["date:2027-03-01", "id:gpt-5-old"]
    )
    assert 'models = ["gpt-5-old"]' in model[0]


def test_markdown_with_html_tables_inside_is_read_as_text():
    page = (
        "# Deprecations\n\n<table><tr><td>`gemini-2.0-flash`</td><td>June 1, 2026</td></tr></table>"
    )
    assert watch.readable(page) == "# Deprecations `gemini-2.0-flash` June 1, 2026"


def test_a_table_row_is_quoted_not_the_whole_table():
    row = (
        "model release shutdown replacement " * 20
        + "gemini-1 May 1, 2027 gemini-2 "
        + "x y z " * 80
    )
    [block] = drafts.draft("google-genai", "p", row, ["date:2027-05-01"])
    quote = block.splitlines()[2]  # after the ```toml line and "# From …"
    assert "gemini-1 May 1, 2027 gemini-2" in quote and len(quote) < 340


def test_one_sentence_with_two_dates_gives_one_draft():
    text = (
        "Starting January 13, 2027, and reaching all workspaces by January 20, 2027, menus change."
    )
    assert len(drafts.draft("slack", "p", text, ["date:2027-01-13", "date:2027-01-20"])) == 1


def test_timeouts_and_server_errors_are_retried_but_not_missing_pages(monkeypatch):
    monkeypatch.setattr(watch, "WAITS", (0, 0))
    calls = []

    class Response:
        headers = Message()

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def read(self):
            return b"ok"

    def flaky(request, timeout):
        calls.append(request.full_url)
        if len(calls) < 3:
            raise TimeoutError("The read operation timed out")
        return Response()

    monkeypatch.setattr(watch.urllib.request, "urlopen", flaky)
    assert watch.fetch("https://example.com") == "ok" and len(calls) == 3

    def missing(request, timeout):
        calls.append(request.full_url)
        raise urllib.error.HTTPError(request.full_url, 404, "Not Found", Message(), None)

    calls.clear()
    monkeypatch.setattr(watch.urllib.request, "urlopen", missing)
    with pytest.raises(urllib.error.HTTPError):
        watch.fetch("https://example.com")
    assert len(calls) == 1

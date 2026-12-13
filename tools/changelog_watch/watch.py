"""Fetch every provider's deprecation page, compare its facts with the last run, report.

    uv run python -m tools.changelog_watch.watch --report watch-report.md

Writes watch/facts/<provider>.json and a Markdown report. The report lists only what
can mean a new deprecation: new model IDs, new API paths and new dates still to come.
Past dates (a changelog's daily posts) are stored but not reported. Exits 0 even when
pages change or can't be fetched: the report says so.
"""

from __future__ import annotations

import argparse
import json
import os
import urllib.request
from datetime import date
from pathlib import Path

from deprecify.known_apis import PROVIDER_INFO
from tools.changelog_watch.facts import facts, text_of

AGENT = "deprecify-changelog-watch (+https://github.com/Deprecify-Labs/deprecify)"


def fetch(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310 (https only)
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="replace")


def compare(old: list[str], new: list[str]) -> tuple[list[str], list[str]]:
    """(added, removed) facts."""
    return sorted(set(new) - set(old)), sorted(set(old) - set(new))


def relevant(added: list[str], today: str) -> list[str]:
    """New model IDs and API paths, and new dates that haven't passed yet."""
    return [fact for fact in added if not fact.startswith("date:") or fact[5:] >= today]


def section(name: str, url: str, added: list[str]) -> str:
    shown = ", ".join(f"`{fact}`" for fact in added[:80])
    more = f" and {len(added) - 80} more" if len(added) > 80 else ""
    return f"### {PROVIDER_INFO[name].title} (`{name}`)\n\n<{url}>\n\nNew: {shown}{more}\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", type=Path, default=Path("watch/facts"))
    parser.add_argument("--report", type=Path, default=Path("watch-report.md"))
    parser.add_argument("--only", help="Only providers whose name contains this text.")
    args = parser.parse_args(argv)
    args.state.mkdir(parents=True, exist_ok=True)
    changed, failed, empty, today = [], [], [], date.today().isoformat()
    for name, provider in sorted(PROVIDER_INFO.items()):
        url = provider.changelog
        if not url.startswith("https://") or (args.only and args.only not in name):
            continue
        path = args.state / f"{name}.json"
        old = json.loads(path.read_text())["facts"] if path.exists() else []
        try:
            new = facts(text_of(fetch(url)))
        except (OSError, ValueError) as exc:
            failed.append(f"- `{name}`: {url} ({exc.__class__.__name__}: {exc})")
            continue
        if not new:
            empty.append(f"- `{name}`: <{url}>")
            continue
        added, removed = compare(old, new)
        if added or removed:
            path.write_text(json.dumps({"url": url, "facts": new}, indent=1) + "\n")
        if news := relevant(added, today):
            changed.append(section(name, url, news))
    report = ["# New facts on providers' deprecation pages", ""]
    report += changed or ["Nothing new since the last run.", ""]
    if empty:
        report += ["## Pages with no facts", "", "They load their content with JavaScript:"]
        report += ["check them by hand.", "", *empty, ""]
    if failed:
        report += ["## Pages that couldn't be fetched", "", *failed, ""]
    args.report.write_text("\n".join(report))
    if output := os.environ.get("GITHUB_OUTPUT"):  # lets the workflow skip quiet weeks
        with open(output, "a") as handle:
            handle.write(f"changed={len(changed)}\n")
    print(f"{len(changed)} with news, {len(empty)} empty, {len(failed)} failed: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

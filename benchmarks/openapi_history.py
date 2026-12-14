"""Check `deprecify diff` against real changes in OpenAI's published OpenAPI spec.

    uv run python benchmarks/openapi_history.py

Each case diffs one commit of https://github.com/openai/openai-openapi (MIT licence)
against its parent, pinned to exact commits, and checks the result against what
the commit and OpenAI's deprecations page say happened. The specs are read over
https into memory; nothing is saved. Exits 1 if any expectation fails.
"""

from __future__ import annotations

from collections import Counter
from datetime import date

from deprecify.openapi import diff

SPEC = "https://raw.githubusercontent.com/openai/openai-openapi/{}/openapi.json"


def evals(report) -> list[str]:
    deprecated = [c for c in report.changes if c.rule == "operation-deprecated"]
    problems = [] if len(deprecated) == 12 else [f"expected 12 deprecations, got {len(deprecated)}"]
    problems += [
        f"{c.operation}: sunset {c.sunset}" for c in deprecated if c.sunset != date(2026, 11, 30)
    ]
    problems += [f"unexpected {c.level}: {c.rule}" for c in report.changes if c.level == "breaking"]
    return problems


def local_shell(report) -> list[str]:
    rules = Counter(c.rule for c in report.changes)
    problems = [] if rules["request-variant-removed"] else ["no removed request variants found"]
    problems += [f"unexpected rule {rule}" for rule in rules if rule != "request-variant-removed"]
    problems += [c.message for c in report.changes if "LocalShell" not in c.message]
    return problems


def spelling_only(report) -> list[str]:
    return [f"{c.level} {c.rule} at {c.operation} {c.where}" for c in report.changes]


def agents_added(report) -> list[str]:
    added = sum(1 for c in report.changes if c.rule == "operation-added")
    problems = [] if added else ["no added operations found"]
    problems += [
        f"unexpected {c.rule} at {c.operation}" for c in report.changes if c.level != "safe"
    ]
    return problems


CASES = [
    ("Evals API deprecated, shutdown 30 Nov 2026", "6257cc33b11f3ade32208b567dcfb44a26e6d1e0",
     "952409d59af9b1e5b3e6883aca686a6029bc9db2", evals),
    ("Local Shell tool removed", "c8fd55bb60522149110623a141c765ef697b7bd1",
     "05379f5cbe83431fea1321e587f3e37b40ca9d2d", local_shell),
    ("enum replaced by const (no real change)", "6ca8044b88e22bdd8dff006ddbce24b17510c036",
     "e60bcc14e7db9e96a488e0883a46537638d7b6fb", spelling_only),
    ("Agents API added", "1a1d437d8e09bf03745c089cb5981d1686a18c9e",  # gitleaks:allow (commit ID)
     "15f98ccabc989163484c69a5bd67b3bd5f7c1d28", agents_added),
]  # fmt: skip


def main() -> int:
    failed = 0
    for title, old, new, check in CASES:
        report = diff(SPEC.format(old), SPEC.format(new))
        counts = Counter(change.level for change in report.changes)
        problems = check(report)
        failed += bool(problems)
        print(f"{'FAIL' if problems else 'ok  '}  {title}: {dict(counts) or 'no changes'}")
        for problem in problems[:5]:
            print(f"      {problem}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

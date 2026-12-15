"""`deprecify agent-check` as one self-contained HTML page, to share: the score, each task's
attempts with their code, and what agents got wrong about the API."""

from __future__ import annotations

from deprecify.agentcheck.model import Outcome, Report
from deprecify.output.agent_text import SECTIONS, patterns, score_line
from deprecify.output.html import esc, page


def _tiles(report: Report) -> str:
    code, operations, unknown = patterns(report)
    failed = len(report.outcomes) - report.passed()
    tiles = [(report.passed(), "worked", "later"), (failed, "failed", "overdue"),
             (sum(code.values()) + sum(operations.values()), "deprecated uses", "d30"),
             (sum(unknown.values()), "invented endpoints", "d90")]  # fmt: skip
    cells = "".join(
        f"<div class='tile {cls}'><b>{n}</b><span>{esc(name)}</span></div>"
        for n, name, cls in tiles
    )
    return f"<section class='tiles' aria-label='Summary'>{cells}</section>"


def _attempt(number: int, outcome: Outcome) -> str:
    state, cls = ("worked", "later") if outcome.passed else ("failed", "overdue")
    notes = [*outcome.reasons,
             *(f"Deprecated in its code: {d}" for d in outcome.deprecated_code),
             *(f"Called a deprecated operation: {d}" for d in outcome.deprecated_operations),
             *(f"Called an endpoint the API lacks: {u}" for u in outcome.unknown)]  # fmt: skip
    items = "".join(f"<li>{esc(note)}</li>" for note in notes)
    attempt = outcome.attempt
    code = attempt.code or attempt.note
    return (
        f"<details><summary><span class='badge {cls}'>{state}</span>"
        f"<span class='title'>Attempt {number}</span>"
        f"<div class='meta'>{attempt.turns} turns · ${attempt.cost:.2f}</div></summary>"
        f"<div class='body'>{f'<ul>{items}</ul>' if items else ''}"
        f"<pre><code>{esc(code)}</code></pre></div></details>"
    )


def render(report: Report) -> str:
    subtitle = f"{report.provider} · by {report.agent} · programs ran in {report.sandbox}"
    body = _tiles(report) + f"<h2>{esc(score_line(report))}</h2>"
    for task, outcomes in report.by_task().items():
        worked = sum(o.passed for o in outcomes)
        body += f"<h3>{esc(task)}: {worked} of {len(outcomes)} worked</h3>"
        body += "".join(_attempt(n, o) for n, o in enumerate(outcomes, 1))
    total = len(report.outcomes)
    for title, counts in zip(SECTIONS, patterns(report), strict=True):
        if counts:
            rows = "".join(
                f"<li>{esc(name)} ({n} of {total} attempts)</li>"
                for name, n in counts.most_common()
            )
            body += f"<h3>{esc(title)}</h3><ul>{rows}</ul>"
    if report.skipped:
        body += (
            "<h3>Not run</h3><ul>" + "".join(f"<li>{esc(s)}</li>" for s in report.skipped) + "</ul>"
        )
    return page("Deprecify agent check", subtitle, body)

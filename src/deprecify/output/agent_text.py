"""`deprecify agent-check` as text and JSON: how often agents built each integration that
worked, why the others failed, and which deprecated patterns and invented endpoints they used."""

from __future__ import annotations

from collections import Counter

from deprecify.agentcheck.model import Outcome, Report
from deprecify.output.labels import plural

SECTIONS = ("Deprecated patterns agents wrote", "Deprecated operations agents called",
            "Endpoints agents invented")  # fmt: skip


def score_line(report: Report) -> str:
    total = len(report.outcomes)
    share = f" ({report.passed() / total:.0%})" if total else ""
    return (
        f"{report.passed()} of {plural(total, 'attempt')} worked{share} · cost ${report.cost():.2f}"
    )


def patterns(report: Report) -> tuple[Counter, Counter, Counter]:
    """How many attempts used each deprecated pattern, deprecated operation and unknown endpoint."""
    code, operations, unknown = Counter(), Counter(), Counter()
    for outcome in report.outcomes:
        code.update({item.rsplit(" (line", 1)[0] for item in outcome.deprecated_code})
        operations.update(set(outcome.deprecated_operations))
        unknown.update(set(outcome.unknown))
    return code, operations, unknown


def _attempt(number: int, outcome: Outcome) -> list[str]:
    mark = "✔" if outcome.passed else "✖"
    lines = [
        f"  {mark} attempt {number}"
        + (f": {'; '.join(outcome.reasons)}" if outcome.reasons else "")
    ]
    lines += [f"      deprecated in its code: {item}" for item in outcome.deprecated_code]
    lines += [f"      called a deprecated operation: {op}" for op in outcome.deprecated_operations]
    lines += [f"      called an endpoint the API doesn't have: {op}" for op in outcome.unknown]
    return lines


def render(report: Report) -> str:
    head = [f"Agent check: {report.provider}, by {report.agent}"]
    lines = [*head, f"Programs ran in {report.sandbox}.", "", score_line(report), ""]
    for task, outcomes in report.by_task().items():
        lines.append(f"{task}: {sum(o.passed for o in outcomes)} of {len(outcomes)} worked")
        for number, outcome in enumerate(outcomes, 1):
            lines += _attempt(number, outcome)
        lines.append("")
    total = len(report.outcomes)
    for title, counts in zip(SECTIONS, patterns(report), strict=True):
        if counts:
            lines.append(f"{title}:")
            lines += [f"  {name} ({n} of {total} attempts)" for name, n in counts.most_common()]
            lines.append("")
    lines += [f"Not run: {item}" for item in report.skipped]
    return "\n".join(lines).rstrip() + "\n"


def to_dict(report: Report) -> dict:
    def outcome(o: Outcome) -> dict:
        a = o.attempt
        return {"task": a.task, "passed": o.passed, "reasons": o.reasons, "turns": a.turns,
                "cost": round(a.cost, 4), "note": a.note, "calls": o.calls, "unknown": o.unknown,
                "deprecated_operations": o.deprecated_operations,
                "deprecated_code": o.deprecated_code, "code": a.code}  # fmt: skip

    return {"provider": report.provider, "agent": report.agent, "sandbox": report.sandbox,
            "attempts": len(report.outcomes), "passed": report.passed(),
            "cost": round(report.cost(), 4), "skipped": report.skipped,
            "outcomes": [outcome(o) for o in report.outcomes]}  # fmt: skip

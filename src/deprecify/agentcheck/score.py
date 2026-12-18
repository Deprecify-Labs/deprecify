"""How an attempt went: did the program call what the task needs, and succeed? Did it call
endpoints the API doesn't have, or ones the spec marks deprecated? Does its code use
deprecated SDK calls or retired models (as `deprecify check` sees them)?

A task passes when every expected operation got a successful answer and the program exited
with 0. Deprecated uses don't fail it: they're reported beside it, for the provider to see.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from deprecify.agentcheck.model import Attempt, Outcome, Task
from deprecify.agentcheck.run import PER_PROGRAM, Ran
from deprecify.deprecations import check


def deprecated_in(code: str) -> list[str]:
    """`deprecify check` on the program alone: each finding's title and lines."""
    with tempfile.TemporaryDirectory(prefix="deprecify-agent-") as temp:
        (Path(temp) / "solution.py").write_text(code, encoding="utf-8")
        report = check(Path(temp))
    found = []
    for finding in report.findings:
        lines = sorted({site.line for site in finding.sites})
        found.append(f"{finding.deprecation.title} (line {', '.join(map(str, lines))})")
    return found


def judge(task: Task, attempt: Attempt, ran: Ran | None) -> Outcome:
    if not attempt.code or ran is None:
        return Outcome(attempt, False, [attempt.note or "the agent gave no program"])
    reasons = []
    for operation in task.expect:
        tries = [c for c in ran.calls if c.get("operation") == operation]
        if any(200 <= c.get("status", 0) < 300 for c in tries):
            continue
        lacked = sorted({gap for c in tries for gap in c.get("missing") or []})
        reasons.append(f"called {operation}, but it lacked {', '.join(lacked)}" if lacked
                       else f"called {operation}, which failed" if tries
                       else f"never called {operation}")  # fmt: skip
    if ran.exit_code == 124:
        reasons.append(f"the program didn't finish in {PER_PROGRAM} seconds")
    elif ran.exit_code != 0:
        reasons.append(f"the program exited with {ran.exit_code}")
    return Outcome(
        attempt, not reasons, reasons, ran.calls,
        unknown=sorted({c["operation"] for c in ran.calls if c.get("status") == 404}),
        deprecated_operations=sorted({c["operation"] for c in ran.calls if c.get("deprecated")}),
        deprecated_code=deprecated_in(attempt.code), output=ran.output,
    )  # fmt: skip

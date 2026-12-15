"""A pull request's description for a migration (`deprecify migrate --format markdown`).

Says what changed and why, links each provider's own notice, gives the verification result
when there is one, and lists what a person should check. Deprecify never merges anything.
"""

from __future__ import annotations

from datetime import date

from deprecify.deprecations import check, when
from deprecify.migrate import RECIPES, MigrationReport
from deprecify.output.verify_text import MARK, _counts

FOOTER = ("Opened by [Deprecify](https://github.com/Deprecify-Labs/deprecify). It never "
          "merges anything: review the diff and run your checks before merging.")  # fmt: skip


def _why(used: list[str], root: str) -> list[str]:
    """The deprecations behind the change: what the recipes fix that this code uses."""
    ids = {entry for r in RECIPES if r.id in used for entry in r.entries}
    rows = [f.deprecation for f in check(root).findings if f.deprecation.id in ids]
    if not rows:
        return []
    lines = ["| Deprecated | When | Provider's notice |", "|---|---|---|"]
    lines += [f"| {e.title} | {when(e, date.today())} | [{e.provider}]({e.source}) |" for e in rows]
    return ["### Why", "", *lines, ""]


def render_pr(report: MigrationReport, checked=None) -> str:
    used = sorted({r for c in report.changes for r in c.recipes})
    titles = [r.title for r in RECIPES if r.id in used]
    lines = [f"## {'; '.join(titles) or 'Deprecify migration'}", "",
             "This pull request moves code off APIs and models their providers have deprecated "
             "or retired, using Deprecify's tested recipes.", ""]  # fmt: skip
    lines += _why(used, report.root)
    lines += ["### Changes", ""]
    lines += [f"- `{c.file}` ({', '.join(c.recipes)})" for c in report.changes] or ["- None"]
    lines += ["", "### Verification", ""]
    if checked is None:
        lines.append("Not verified here: run the project's tests before merging.")
    elif checked.error:
        lines.append(f"Couldn't run the tests: {checked.error.splitlines()[0]}")
    else:
        lines += [f"The project's tests ran before and after, in {checked.sandbox}.", "",
                  f"- Before: {_counts(checked.before)}",
                  f"- After: {_counts(checked.after)}", ""]  # fmt: skip
        lines += [f"- {MARK[x.label]} **{x.label}** `{x.file}`: {x.reason}" for x in checked.labels]
        lines += [f"- Left out: {recipe}, which broke {', '.join(sorted(tests))}"
                  for recipe, tests in sorted(checked.broken.items())]  # fmt: skip
    if report.notes:
        lines += ["", "### To check by hand", ""]
        lines += [f"- `{n.file}:{n.line}`: {n.message}" for n in report.notes]
    return "\n".join([*lines, "", "---", FOOTER]) + "\n"

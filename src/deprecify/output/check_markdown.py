"""`deprecify check` as Markdown, ready for a pull-request comment or job summary."""

from __future__ import annotations

from deprecify.deprecations import CheckReport, bucket
from deprecify.output.check_text import summary
from deprecify.output.labels import EMOJI, deadline, files_line, pinned_lines, plural, unread


def render(report: CheckReport, show_sites: int = 20) -> str:
    scan = report.scan
    lines = [
        f"## Deprecify check: {summary(report)}",
        "",
        f"As of {report.as_of:%d %b %Y} · {files_line(scan.files_scanned, scan.languages)} · "
        f"{plural(report.checked, 'deprecation')} checked",
    ]
    if missed := unread(report.scan.errors):  # a quote block: this isn't a clean bill
        lines += ["", f"> ⚠️ {missed[0]}", *[f"> - `{line.strip()}`" for line in missed[1:]]]
    if not report.findings:
        return "\n".join(lines) + "\n"
    lines += ["", "| | Deprecation | Provider | Deadline | Places |", "|---|---|---|---|---|"]
    for finding in report.findings:
        entry, name = finding.deprecation, bucket(finding.deprecation, report.as_of)
        lines.append(
            f"| {EMOJI[name]} {name} | {entry.title} | {entry.provider} | "
            f"{deadline(entry, report.as_of)} | {len(finding.sites)} |"
        )
    for finding in report.findings:
        entry = finding.deprecation
        lines += ["", f"<details><summary>{entry.title}</summary>", ""]
        if entry.replacement:
            lines.append(f"**Replace with:** {entry.replacement}  ")
        lines.append(f"**Source:** <{entry.source}>")
        lines += [f"  \n{line}" for line in pinned_lines(finding)]
        if entry.notes:
            lines += ["", entry.notes]
        lines.append("")
        lines += [f"- `{s.file}:{s.line}` `{s.symbol}`" for s in finding.sites[:show_sites]]
        if len(finding.sites) > show_sites:
            lines.append(f"- … and {len(finding.sites) - show_sites} more")
        lines += ["", "</details>"]
    return "\n".join(lines) + "\n"

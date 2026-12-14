"""The "Your code" part of `deprecify diff --code`: which places each change reaches."""

from __future__ import annotations

from dataclasses import asdict
from itertools import groupby

from deprecify.links import CodeReport
from deprecify.openapi import BREAKING
from deprecify.output.labels import plural

ICON = {BREAKING: "✖"}


def headline(code: CodeReport) -> str:
    places = {(p.file, p.line) for r in code.reaches for p in r.places}
    changes = plural(len(code.reaches), "change")
    verb = "reaches" if len(code.reaches) == 1 else "reach"
    return f"{changes} {verb} {plural(len(places), 'place')} in your code"


def _coverage(code: CodeReport) -> str:
    total = code.linked + code.unlinked
    whose = f"{code.provider} SDK and HTTP calls" if code.provider else "raw HTTP calls"
    text = f"Linked {code.linked} of {plural(total, 'call')} ({whose}) to operations in the specs."
    if code.provider is None:
        text += " Pass --provider to link SDK calls too."
    return text


def render(code: CodeReport) -> list[str]:
    lines = ["", f"YOUR CODE: {headline(code)}", f"  {code.root}"]
    for operation, reaches in groupby(code.reaches, key=lambda r: r.change.operation):
        lines.append(f"  {operation}")
        for reach in reaches:
            change = reach.change
            lines.append(f"    {ICON.get(change.level, '△')} {change.where}: {change.message}")
            lines += [f"        {p.file}:{p.line}  {p.status}" for p in reach.places]
    lines.append(f"  {_coverage(code)}")
    return lines


def render_markdown(code: CodeReport) -> list[str]:
    lines = ["", f"### Your code: {headline(code)}", ""]
    for reach in code.reaches:
        change = reach.change
        lines.append(f"- **{change.operation}** `{change.where}`: {change.message}")
        lines += [f"  - `{p.file}:{p.line}` {p.status}" for p in reach.places]
    return [*lines, "", _coverage(code)]


def to_dict(code: CodeReport) -> dict:
    return {
        "root": code.root,
        "provider": code.provider,
        "linked_calls": code.linked,
        "unlinked_calls": code.unlinked,
        "reaches": [
            {
                "level": r.change.level,
                "rule": r.change.rule,
                "operation": r.change.operation,
                "where": r.change.where,
                "message": r.change.message,
                "places": [asdict(place) for place in r.places],
            }
            for r in code.reaches
        ],
    }

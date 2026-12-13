"""`deprecify check` as SARIF 2.1.0, for GitHub code scanning and other tools."""

from __future__ import annotations

import json

from deprecify import __version__
from deprecify.deprecations import CheckReport, bucket
from deprecify.deprecations.deadlines import DAYS_30, DAYS_90, OVERDUE
from deprecify.output.labels import deadline

SCHEMA = "https://json.schemastore.org/sarif-2.1.0.json"
LEVEL = {OVERDUE: "error", DAYS_30: "warning", DAYS_90: "warning"}  # anything else: note


def _rule(entry) -> dict:
    help_text = f"{entry.title}. Replace with: {entry.replacement or 'see the source'}."
    return {
        "id": entry.id,
        "name": "".join(part.title() for part in entry.id.split("-")),
        "shortDescription": {"text": entry.title},
        "fullDescription": {"text": help_text},
        "helpUri": entry.source,
        "help": {"text": f"{help_text} Source: {entry.source}"},
        "properties": {"tags": ["deprecation", entry.provider, entry.kind]},
    }


def to_dict(report: CheckReport) -> dict:
    rules, results = [], []
    for finding in report.findings:
        entry = finding.deprecation
        rules.append(_rule(entry))
        message = f"{entry.title}: {deadline(entry, report.as_of)}."
        if entry.replacement:
            message += f" Replace with: {entry.replacement}"
        for site in finding.sites:
            location = {
                "artifactLocation": {"uri": site.file.replace("\\", "/"), "uriBaseId": "%SRCROOT%"},
                "region": {"startLine": site.line},
            }
            results.append(
                {
                    "ruleId": entry.id,
                    "level": LEVEL.get(bucket(entry, report.as_of), "note"),
                    "message": {"text": message},
                    "locations": [{"physicalLocation": location}],
                }
            )
    driver = {
        "name": "Deprecify",
        "version": __version__,
        "informationUri": "https://github.com/Deprecify-Labs/deprecify",
        "rules": rules,
    }
    return {
        "$schema": SCHEMA,
        "version": "2.1.0",
        "runs": [{"tool": {"driver": driver}, "results": results}],
    }


def render(report: CheckReport) -> str:
    return json.dumps(to_dict(report), indent=2) + "\n"

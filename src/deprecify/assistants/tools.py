"""What an assistant asks before it writes a model or SDK call: is it retired, and what
does that mean for this code? Plain dictionaries, so any client can show them."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from deprecify.deprecations import bucket, check, load, when
from deprecify.deprecations.freshness import released
from deprecify.deprecations.literals import LiteralFinder
from deprecify.deprecations.patterns import matches_symbol, matches_url

MAX_PLACES = 20


def _entry(entry, today: date) -> dict:
    return {
        "id": entry.id,
        "provider": entry.provider,
        "title": entry.title,
        "kind": entry.kind,
        "when": when(entry, today),
        "urgency": bucket(entry, today),
        "replacement": entry.replacement,
        "source": entry.source,
    }


def _age() -> dict:
    """When this copy's data is from, so an assistant can weigh a "not retired"."""
    when = released()
    return {"data_from": when.isoformat() if when else None}


def is_retired(name: str, knowledge_base=None) -> dict:
    """A model ID ("gpt-4o", "openai/gpt-4o"), an SDK symbol ("openai.ChatCompletion.create")
    or an API URL, looked up in the knowledge base."""
    kb, today, name = knowledge_base or load(), date.today(), name.strip()
    found = LiteralFinder(kb.models).split(name)
    if found is not None:
        model = found[1]
        entries = [_entry(e, today) | {"replace_with": kb.final(model)} for e in kb.models[model]]
        return {"name": name, "retired": True, "model": model, "found": entries, **_age()}
    entries = [
        _entry(entry, today)
        for entry in kb.entries
        for ecosystem, patterns in entry.symbols.items()
        if any(
            matches_url(p, name) if ecosystem == "http" else matches_symbol(p, name)
            for p in patterns
        )  # fmt: skip
    ]
    unique = list({item["id"]: item for item in entries}.values())
    return {"name": name, "retired": bool(unique), "found": unique, **_age()}


def check_code(path: str = ".", file: str | None = None) -> dict:
    """What the knowledge base flags in a repository, or in one file of it."""
    report = check(Path(path))
    today, findings = report.as_of, []
    for finding in report.findings:
        sites = [s for s in finding.sites if file is None or s.file == file]
        if sites:
            places = [f"{s.file}:{s.line} {s.symbol}" for s in sites[:MAX_PLACES]]
            more = len(sites) - len(places)
            findings.append(_entry(finding.deprecation, today)
                            | {"places": places, "more_places": more})  # fmt: skip
    return {"root": report.scan.root, "files_scanned": report.scan.files_scanned,
            "findings": findings}  # fmt: skip

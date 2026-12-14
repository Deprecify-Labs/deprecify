"""`deprecify apis`: the API providers and SDK packages Deprecify recognises."""

from __future__ import annotations

import json
from dataclasses import asdict
from typing import Annotated

import typer

from deprecify.cli.common import Ecosystems, Format, Output, ecosystems, emit, fail, fmt
from deprecify.known_apis import CATEGORIES, KNOWN_APIS, PROVIDER_INFO, KnownApi, Provider
from deprecify.output.labels import LANGUAGE, plural

Search = Annotated[str | None, typer.Argument(help="Only providers whose name contains this.")]
Category = Annotated[
    str | None, typer.Option("--category", "-c", help="Only categories containing this text.")
]


def _table(providers: list[Provider], packages: dict[str, list[KnownApi]], md: bool) -> list[str]:
    count = sum(len(packages[p.name]) for p in providers)
    lines = [f"{plural(len(providers), 'API provider')}, {plural(count, 'SDK package')}"]
    for name in CATEGORIES:
        group = [p for p in providers if p.category == name]
        if not group:
            continue
        lines += ["", f"### {name}" if md else name]
        if md:
            lines += ["", "| Provider | Languages | API host | Changelog |", "|---|---|---|---|"]
        for p in group:
            names = dict.fromkeys(LANGUAGE[a.ecosystem] for a in packages[p.name])
            langs = ", ".join(names) or "HTTP only"
            host = p.base_urls[0] if p.base_urls else ""
            if md:
                log = f"[link]({p.changelog})" if p.changelog else ""
                lines.append(f"| {p.title} (`{p.name}`) | {langs} | {host} | {log} |")
            else:
                lines.append(f"  {p.name:22} {p.title:36} {langs:22} {host}")
    return lines


def apis(
    search: Search = None,
    category: Category = None,
    ecosystem: Ecosystems = None,
    output_format: Annotated[Format, fmt("text, json or markdown")] = Format.text,
    output: Output = None,
) -> None:
    """List the API providers Deprecify recognises, their SDKs, API hosts and changelogs."""
    if output_format in (Format.sarif, Format.html):
        fail("apis supports --format text, json or markdown")
    wanted = ecosystems(ecosystem)
    providers = [
        p
        for p in PROVIDER_INFO.values()
        if (not search or search.lower() in f"{p.name} {p.title}".lower())
        and (not category or category.lower() in p.category.lower())
    ]
    packages = {p.name: [a for a in KNOWN_APIS if a.provider == p.name] for p in providers}
    if wanted:
        providers = [p for p in providers if any(a.ecosystem in wanted for a in packages[p.name])]
    if output_format == Format.json:
        data = [{**asdict(p), "packages": [asdict(a) for a in packages[p.name]]} for p in providers]
        emit(json.dumps(data, indent=2) + "\n", output)
    else:
        emit(
            "\n".join(_table(providers, packages, output_format == Format.markdown)) + "\n", output
        )

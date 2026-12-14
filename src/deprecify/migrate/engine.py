"""Run recipes over a repository: `check` says which files each recipe should look at."""

from __future__ import annotations

import os
from collections.abc import Iterable
from pathlib import Path

from deprecify.deprecations import KnowledgeBase, check, load
from deprecify.migrate.manifests import set_requirement
from deprecify.migrate.model import FileChange, MigrationReport, Note
from deprecify.migrate.recipe import Recipe
from deprecify.migrate.recipes import RECIPES, recipe
from deprecify.models import CallSite
from deprecify.scanner.files import walk

LOCKFILES = ("poetry.lock", "uv.lock", "Pipfile.lock", "pdm.lock", "requirements.lock")


def _files(chosen: Recipe, report, sources: list[str], read) -> dict[str, list[CallSite]]:
    """The files a recipe should rewrite: those its entries flag, and any it also wants
    (test files that patch "openai.ChatCompletion.create" by name, for example)."""
    found: dict[str, list[CallSite]] = {}
    for finding in report.findings:
        if chosen.matches(finding.deprecation):
            for site in finding.sites:
                found.setdefault(site.file, []).append(site)
    if not found:  # nothing in this repository needs the recipe
        return {}
    for file in sources:
        if file not in found and file.endswith(chosen.suffixes) and chosen.also(read(file)):
            found[file] = []
    return {f: s for f, s in sorted(found.items()) if f.endswith(chosen.suffixes)}


def migrate(
    root: str | os.PathLike[str],
    recipes: Iterable[str] = (),
    *,
    exclude: Iterable[str] = (),
    knowledge_base: KnowledgeBase | None = None,
) -> MigrationReport:
    """What every recipe (or the ones named) would change. Writes nothing."""
    kb = knowledge_base if knowledge_base is not None else load()
    chosen = [recipe(name) for name in recipes] or list(RECIPES)
    report = check(root, exclude=exclude, knowledge_base=kb)
    base = Path(report.scan.root)
    sources, manifests = walk(base, tuple(exclude))
    texts: dict[str, str] = {}

    def read(file: str) -> str:
        if file not in texts:
            texts[file] = (base / file).read_bytes().decode("utf-8-sig", errors="replace")
        return texts[file]

    out = MigrationReport(str(base), [r.id for r in chosen])
    originals: dict[str, str] = {}
    changed_by: dict[str, list[str]] = {}

    def change(file: str, after: str, by: str) -> None:
        originals.setdefault(file, read(file))
        texts[file] = after
        changed_by.setdefault(file, []).append(by)

    source_files = [p.relative_to(base).as_posix() for p in sources]
    manifest_files = [p.relative_to(base).as_posix() for p in manifests]
    for current in chosen:
        touched = False
        for file, sites in _files(current, report, source_files, read).items():
            before = read(file)
            after, notes = current.rewrite(before, file, sites, kb)
            out.notes += notes
            if after != before:
                change(file, after, current.id)
                touched = True
        if touched and current.requirement:
            for file, after in _requirement(current, manifest_files, read, out.notes):
                change(file, after, current.id)
    for file, before in originals.items():
        out.changes.append(FileChange(file, before, texts[file], changed_by[file]))
    return out


def _requirement(current: Recipe, manifests: list[str], read, notes: list[Note]):
    """(file, new text) for each manifest that declares the recipe's package."""
    package, spec = current.requirement  # type: ignore[misc]
    for file in manifests:
        text = read(file)
        if package not in text:
            continue
        if file.endswith(LOCKFILES):
            notes.append(Note(file, 1, current.id, f"Update the lockfile for {package}{spec}"))
            continue
        after = set_requirement(text, file, package, spec)
        if after != text:
            yield file, after
        elif file.endswith(("setup.py", "setup.cfg")):
            notes.append(Note(file, 1, current.id, f"Change {package} here to {package}{spec}"))

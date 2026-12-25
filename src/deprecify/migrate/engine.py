"""Run recipes over a repository: `check` says which files each recipe should look at."""

from __future__ import annotations

import os
from collections.abc import Iterable
from pathlib import Path

from deprecify import textfile
from deprecify.deprecations import KnowledgeBase, check, load
from deprecify.migrate.model import FileChange, MigrationReport, Note
from deprecify.migrate.recipe import Recipe
from deprecify.migrate.recipes import RECIPES, recipe
from deprecify.models import CallSite
from deprecify.scanner.files import walk

LINK = "Not changed: a symbolic link. The file it points to is changed if it's in this repository"

NOT_TEXT = "Not changed: this file isn't UTF-8 text. Save it as UTF-8, then run this again"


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
    extra: Iterable[Recipe] = (),
) -> MigrationReport:
    """What every recipe (or the ones named) would change. Writes nothing. `extra` adds
    recipes not built in, such as a provider kit's (--kit)."""
    kb = knowledge_base if knowledge_base is not None else load()
    chosen = [recipe(name, extra) for name in recipes] or [*RECIPES, *extra]
    report = check(root, exclude=exclude, knowledge_base=kb)
    base = Path(report.scan.root)
    sources, manifests = walk(base, tuple(exclude))
    texts: dict[str, str] = {}

    def read(file: str) -> str:
        if file not in texts:
            texts[file] = textfile.read(base / file)
        return texts[file]

    out = MigrationReport(str(base), [r.id for r in chosen], unread=list(report.scan.errors))
    originals: dict[str, str] = {}
    changed_by: dict[str, list[str]] = {}

    def change(file: str, after: str, by: str) -> None:
        if (base / file).is_symlink():  # writing through it could reach outside the repo
            out.notes.append(Note(file, 1, by, LINK))
            return
        if textfile.LOST in read(file):  # writing it back would spoil those letters
            out.notes.append(Note(file, 1, by, NOT_TEXT))
            return
        originals.setdefault(file, read(file))
        texts[file] = after
        changed_by.setdefault(file, []).append(by)

    source_files = [p.relative_to(base).as_posix() for p in sources]
    manifest_files = [p.relative_to(base).as_posix() for p in manifests]
    for current in chosen:
        touched, done = False, {}
        for file, sites in _files(current, report, source_files, read).items():
            done[file] = (read(file), *current.rewrite(read(file), file, sites, kb))
        for file, (before, after, notes) in current.settle(done).items():
            out.notes += notes
            if after != before:
                change(file, after, current.id)
                touched = True

        def used(needle: str, kinds=current.suffixes) -> bool:  # still in a source file?
            return any(needle in read(f) for f in source_files if f.endswith(kinds))

        for file in manifest_files if touched else ():
            after, notes = current.manifest_edit(read(file), file, used)
            out.notes += notes
            if after != read(file):
                change(file, after, current.id)
    for file, before in originals.items():
        out.changes.append(FileChange(file, before, texts[file], changed_by[file]))
    return out

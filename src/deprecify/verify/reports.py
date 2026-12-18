"""What JavaScript and Java test runs leave: JUnit XML (one file or many), Jest's JSON
results, and line coverage as Istanbul JSON, lcov or JaCoCo XML.

Coverage here is for the whole run, not per test: a line counts as run when any test ran
it. Each reader gives (lines run, lines with code) per file, relative to the project.
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ElementTree
from collections.abc import Iterable
from pathlib import Path

from deprecify.verify.results import outcomes

Lines = tuple[dict[str, set[int]], dict[str, set[int]]]  # (run, with code), by file


def _relative(name: str, tree: Path) -> str:
    for base in (str(tree.resolve()), str(tree), "/work"):
        if name.startswith(base + "/"):
            return name[len(base) + 1 :]
    return name.removeprefix("./")


def junit(files: Iterable[Path]) -> dict[str, str] | None:
    """Every JUnit XML file's tests together; None when there are none."""
    found: dict[str, str] | None = None
    for path in sorted(files):
        if (part := outcomes(path)) is not None:
            found = {**(found or {}), **part}
    return found


def jest(path: Path, tree: Path) -> dict[str, str] | None:
    """Jest's --json results: "src/app.test.js::suite name test name" -> outcome."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    status = {"passed": "passed", "failed": "failed", "pending": "skipped", "skipped": "skipped"}
    return {
        f"{_relative(suite.get('name', ''), tree)}::{case.get('fullName', '')}":
            status.get(case.get("status", ""), "skipped")
        for suite in data.get("testResults", []) for case in suite.get("assertionResults", [])
    }  # fmt: skip


def istanbul(path: Path, tree: Path) -> Lines:
    run: dict[str, set[int]] = {}
    code: dict[str, set[int]] = {}
    data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    for name, info in data.items():
        file = _relative(info.get("path", name), tree)
        for key, span in info.get("statementMap", {}).items():
            lines = set(range(span["start"]["line"], span["end"]["line"] + 1))
            code.setdefault(file, set()).update(lines)
            if info.get("s", {}).get(key, 0):
                run.setdefault(file, set()).update(lines)
    return run, code


def lcov(path: Path, tree: Path) -> Lines:
    run: dict[str, set[int]] = {}
    code: dict[str, set[int]] = {}
    file = ""
    for line in path.read_text(encoding="utf-8").splitlines() if path.is_file() else ():
        if line.startswith("SF:"):
            file = _relative(line[3:].strip(), tree)
        elif line.startswith("DA:"):
            number, count = line[3:].split(",")[:2]
            code.setdefault(file, set()).add(int(number))
            if int(count):
                run.setdefault(file, set()).add(int(number))
    return run, code


def jacoco(path: Path, tree: Path, sources: list[str]) -> Lines:
    """JaCoCo's XML report; `sources` are the source roots (src/main/java) to find files in."""
    run: dict[str, set[int]] = {}
    code: dict[str, set[int]] = {}
    if not path.is_file():
        return run, code
    for package in ElementTree.parse(path).getroot().iter("package"):
        for source in package.iter("sourcefile"):
            name = f"{package.get('name', '')}/{source.get('name', '')}".lstrip("/")
            file = next((f"{r}/{name}" for r in sources if (tree / r / name).is_file()), name)
            for line in source.iter("line"):
                number = int(line.get("nr", "0"))
                code.setdefault(file, set()).add(number)
                if int(line.get("ci", "0")):
                    run.setdefault(file, set()).add(number)
    return run, code

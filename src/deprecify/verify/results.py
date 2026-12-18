"""Read what a test run left: JUnit XML from pytest, and coverage.py's JSON report."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ElementTree
from pathlib import Path

PASSED, FAILED, SKIPPED = "passed", "failed", "skipped"


def outcomes(junit: Path) -> dict[str, str] | None:
    """Test id -> passed, failed or skipped. None when pytest left no report."""
    if not junit.is_file():
        return None
    try:
        root = ElementTree.parse(junit).getroot()
    except ElementTree.ParseError:
        return None
    found: dict[str, str] = {}
    for case in root.iter("testcase"):
        test = f"{case.get('classname', '')}::{case.get('name', '')}"
        tags = {child.tag for child in case}
        found[test] = (
            FAILED if tags & {"failure", "error"} else SKIPPED if "skipped" in tags else PASSED
        )
    return found


def _names(test: str) -> set[str]:
    """The names coverage may give a JUnit test: "tests.test_app::test_x[1]" ->
    {"tests.test_app.test_x", "test_app.test_x"}. Coverage names a test by its import name,
    which can drop the folders the JUnit report keeps; module and function always match."""
    classname, _, name = test.partition("::")
    parts = [*classname.split("."), name.split("[")[0]]
    return {".".join(parts[i:]) for i in range(len(parts) - 1)}


def executed(report: Path, outcomes: dict[str, str] | None = None) -> dict[str, set[int]]:
    """File (relative to the project) -> the lines that passing tests ran, plus lines run
    on import when any test passed. A line only failing tests ran doesn't count."""
    if not report.is_file():
        return {}
    files = json.loads(report.read_text(encoding="utf-8")).get("files", {})
    passed = {name for t, r in (outcomes or {}).items() if r == PASSED for name in _names(t)}
    if passed:
        passed.add("")  # run on import, outside any test
    found: dict[str, set[int]] = {}
    for name, info in files.items():
        contexts = info.get("contexts")
        if contexts is None:  # no per-test record: count every line run, as before
            lines = set(info.get("executed_lines", []))
        else:
            lines = {int(line) for line, tests in contexts.items() if passed & set(tests)}
        found[Path(name).as_posix()] = lines
    return found

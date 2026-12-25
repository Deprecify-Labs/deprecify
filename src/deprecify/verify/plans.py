"""Which toolchain runs a project's tests: the one most of the changed files are written for
(Python on a tie), among those the project has tests for."""

from __future__ import annotations

from pathlib import Path

from deprecify.verify import java_tools, node_tools, project
from deprecify.verify.python_tools import PythonTools

NONE = (
    "the project has no tests Deprecify runs "
    "(pytest, Jest, Vitest, Mocha, node --test, Maven or Gradle)"
)


def choose(root: Path, changed: list[str], cache: Path, kind: str | None = None):
    python = project.plan(root)
    found = [
        PythonTools(python) if python else None,
        node_tools.plan(root),
        java_tools.plan(root, cache),
    ]
    options = [t for t in found if t is not None and kind in (None, t.kind)]
    if not options:
        return None

    def fits(tools) -> tuple[int, int]:  # with no code changed, whose manifests changed
        return (
            sum(file.endswith(tools.files) for file in changed),
            sum(file.endswith(tools.manifests) for file in changed),
        )

    return max(options, key=fits)

"""Install a copy of the project, then run its tests under coverage, in a sandbox."""

from __future__ import annotations

import shlex
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from deprecify.scanner.files import SKIP_DIRS
from deprecify.verify.project import Plan
from deprecify.verify.results import executed, outcomes

OUT = ".deprecify"  # where the run leaves its reports, inside the copy
SECRETS = (".env", ".netrc", ".pypirc", "credentials.json")  # left out of the copy
COVERAGE = f"""[run]
data_file = {OUT}/data
relative_files = true
dynamic_context = test_function
source = .
omit = .venv/*, {OUT}/*
"""


@dataclass
class Run:
    outcomes: dict[str, str] = field(default_factory=dict)  # test id -> passed/failed/skipped
    executed: dict[str, set[int]] = field(default_factory=dict)  # file -> lines the tests ran
    error: str | None = None  # why there are no results: the install or pytest itself failed

    def failed(self) -> set[str]:
        return {test for test, result in self.outcomes.items() if result == "failed"}


def _ignore(directory: str, names: list[str]) -> set[str]:
    return {
        name for name in names
        if name in SKIP_DIRS or name in {".git", OUT}
        or (name.startswith(SECRETS) and not name.endswith((".example", ".sample", ".template")))
    }  # fmt: skip


def copy(root: Path, to: Path, changes: dict[str, str]) -> Path:
    """A copy of `root` without version control, environments or secrets, with `changes`."""
    shutil.copytree(root, to, ignore=_ignore, symlinks=True)
    for file, text in changes.items():
        (to / file).parent.mkdir(parents=True, exist_ok=True)
        (to / file).write_text(text, encoding="utf-8")
    return to


def tail(text: str, lines: int = 25) -> str:
    return "\n".join(text.strip().splitlines()[-lines:])


def run(tree: Path, plan: Plan, sandbox, timeout: int, prefix: str = "") -> Run:
    """Install the copy, then run its tests; `prefix` runs first (to start mock APIs)."""
    install = " ".join(plan.install) + "".join(f" --group {g}" for g in plan.groups)
    venv = f"uv venv -q .venv --python {plan.python}"
    setup = f"{venv} && uv pip install -q --python .venv/bin/python {install}"
    done = sandbox.run(tree, setup, network=True, timeout=timeout, python=plan.python)
    if done.code != 0:
        return Run(error=f"installing the project failed:\n{tail(done.output)}")
    (tree / OUT).mkdir(exist_ok=True)
    (tree / OUT / "coveragerc").write_text(COVERAGE)
    rc = shlex.quote(f"{OUT}/coveragerc")
    test = (f".venv/bin/python -m coverage run --rcfile={rc} -m pytest -q -p no:cacheprovider "
            f"--junitxml={OUT}/junit.xml; code=$?; .venv/bin/python -m coverage json "
            f"--rcfile={rc} -q --show-contexts -o {OUT}/report.json; exit $code")  # fmt: skip
    done = sandbox.run(tree, prefix + test, network=False, timeout=timeout, python=plan.python)
    found = outcomes(tree / OUT / "junit.xml")
    if found is None:
        return Run(error=f"pytest didn't run:\n{tail(done.output)}")
    return Run(found, executed(tree / OUT / "report.json", found))

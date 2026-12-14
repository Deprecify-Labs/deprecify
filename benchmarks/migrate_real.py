"""Migrate a real project from openai 0.x to 1.x, and run its own tests before and after.

    uv run python benchmarks/migrate_real.py --workdir /tmp/deprecify-migrate

jamesturk/scrapeghost, pinned to its last commit on openai 0.x whose own tests pass
(24 November 2023). The next commit, "add json_mode to models", broke 8 of them, and the one
after moved the project to 1.x by hand; six more commits fixed that move. Each run uses a new
virtual environment and installs the openai version the project's own pyproject.toml asks
for: 0.27 before, and after `deprecify migrate` has rewritten it, the 1.x range the recipe
wrote there. Its tests run both times, with no API key set.

This installs the project and runs its tests, so it runs that project's code: read it
first. The `live` tests, which call the real API, are left out. Exits 1 unless the tests
pass both times.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from run import fetch  # benchmarks/run.py: a shallow checkout of one pinned commit

from deprecify.migrate import apply, migrate

REPO, COMMIT = "jamesturk/scrapeghost", "bff3ae5da67c81074da8cba0da01d17cd530f3e7"
PYTHON = "3.11"  # the project asks for ^3.11, and its pinned tiktoken has wheels for it


def tests(project: Path, label: str) -> bool:
    """Install the project as it declares itself, in a fresh environment, and run its tests."""
    venv = project / ".venv"
    shutil.rmtree(venv, ignore_errors=True)
    env = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}
    subprocess.run(["uv", "venv", "-q", "-p", PYTHON, str(venv)], check=True, env=env)
    install = ["uv", "pip", "install", "-q", "-e", ".", "pytest<8"]
    subprocess.run(install, cwd=project, check=True, env={**env, "VIRTUAL_ENV": str(venv)})
    command = [str(venv / "bin" / "python"), "-m", "pytest", "-q", "-rf", "-p",
               "no:cacheprovider", "tests", "--ignore=tests/live"]  # fmt: skip
    result = subprocess.run(command, cwd=project, env=env, capture_output=True, text=True)
    version = [str(venv / "bin" / "python"), "-c", "import openai; print(openai.version.VERSION)"]
    installed = subprocess.run(version, capture_output=True, text=True).stdout.strip()
    print(f"  {label}, openai {installed}: {result.stdout.strip().splitlines()[-1]}")
    for line in result.stdout.splitlines():
        if line.startswith("FAILED"):
            print(f"      {line}")
    return result.returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--workdir", type=Path, required=True, help="Where to clone and run.")
    workdir = parser.parse_args().workdir
    project = workdir / REPO.replace("/", "__")
    fetch(REPO, COMMIT, [], project)
    print(f"{REPO} at {COMMIT[:10]}")
    before = tests(project, "before")
    report = apply(migrate(project, ["openai-python-v1"], exclude=[".venv"]))
    print(f"  deprecify migrate: changed {', '.join(report.written)}")
    after = tests(project, "after")
    subprocess.run(["git", "checkout", "-q", "--", "."], cwd=project, check=True)  # undo
    return 0 if before and after else 1


if __name__ == "__main__":
    sys.exit(main())

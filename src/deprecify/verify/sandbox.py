"""Where a project's install and tests run: a container, or (when asked) this machine.

The container gets a copy of the project and nothing else: no host environment variables,
a read-only system, no added privileges, a non-root user, and for the tests, no network.
Installing dependencies needs the network, so that step runs separately, before.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import uuid
from dataclasses import dataclass
from pathlib import Path

IMAGE = "ghcr.io/astral-sh/uv:0.11.26-python{python}-trixie-slim"  # uv as pinned in CI
SAFE_ENV = ("PATH", "LANG", "LC_ALL", "TMPDIR", "SYSTEMROOT")  # passed on by the local sandbox


@dataclass
class Result:
    code: int
    output: str
    timed_out: bool = False


class Docker:
    name = "a Docker container: no network for the tests, no host environment"
    isolated = True

    def __init__(self, cache: Path) -> None:
        self.cache = cache

    @staticmethod
    def available() -> bool:
        if shutil.which("docker") is None:
            return False
        probe = subprocess.run(["docker", "info"], capture_output=True, timeout=30)
        return probe.returncode == 0

    def run(self, work: Path, script: str, *, network: bool, timeout: int, python: str) -> Result:
        self.cache.mkdir(parents=True, exist_ok=True)
        name = f"deprecify-verify-{uuid.uuid4().hex[:12]}"
        command = [
            "docker", "run", "--rm", "--name", name, "--read-only", "--tmpfs", "/tmp",
            "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--pids-limit", "512",
            "--user", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp",
            "-e", "UV_CACHE_DIR=/cache", "-e", "UV_PYTHON_DOWNLOADS=never",
            "-v", f"{work}:/work", "-v", f"{self.cache}:/cache", "-w", "/work",
            *(() if network else ("--network", "none")),
            IMAGE.format(python=python), "sh", "-c", script,
        ]  # fmt: skip
        try:
            done = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "kill", name], capture_output=True, timeout=60)
            return Result(124, f"timed out after {timeout} s", timed_out=True)
        return Result(done.returncode, done.stdout + done.stderr)


class Local:
    name = "this machine, without a container: the tests can reach the network"
    isolated = False

    def __init__(self, cache: Path) -> None:
        self.cache = cache

    def run(self, work: Path, script: str, *, network: bool, timeout: int, python: str) -> Result:
        env = {key: os.environ[key] for key in SAFE_ENV if key in os.environ}
        env |= {"HOME": str(work / ".deprecify"), "UV_CACHE_DIR": str(self.cache)}
        try:
            done = subprocess.run(["sh", "-c", script], cwd=work, env=env, capture_output=True,
                                  text=True, timeout=timeout)  # fmt: skip
        except subprocess.TimeoutExpired:
            return Result(124, f"timed out after {timeout} s", timed_out=True)
        return Result(done.returncode, done.stdout + done.stderr)

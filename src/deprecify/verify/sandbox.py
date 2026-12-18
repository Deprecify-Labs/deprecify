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

SAFE_ENV = ("PATH", "LANG", "LC_ALL", "TMPDIR", "SYSTEMROOT")  # passed on by the local sandbox


def caches(root: str) -> list[tuple[str, str]]:
    """Where each tool keeps downloads, under one cache folder: uv, npm, corepack, Maven, Gradle."""
    return [("UV_CACHE_DIR", root), ("npm_config_cache", f"{root}/npm"),
            ("COREPACK_HOME", f"{root}/corepack"), ("GRADLE_USER_HOME", f"{root}/gradle"),
            ("MAVEN_OPTS", f"-Dmaven.repo.local={root}/m2")]  # fmt: skip


@dataclass
class Result:
    code: int
    output: str
    timed_out: bool = False


NO_SH = (
    "the local sandbox runs the tests with `sh`, which this machine doesn't have: on Windows,"
    " run Deprecify in WSL or Git Bash, or use --sandbox docker"
)
TEXT = {"text": True, "encoding": "utf-8", "errors": "replace"}  # the same on every OS


def _as_me() -> tuple[str, ...]:
    """Run as this user, so files the tests write stay ours. Windows has no user ids;
    Docker Desktop there maps file ownership itself."""
    return ("--user", f"{os.getuid()}:{os.getgid()}") if hasattr(os, "getuid") else ()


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

    def run(self, work: Path, script: str, *, network: bool, timeout: int, image: str) -> Result:
        self.cache.mkdir(parents=True, exist_ok=True)
        name = f"deprecify-verify-{uuid.uuid4().hex[:12]}"
        env = [part for key, value in caches("/cache") for part in ("-e", f"{key}={value}")]
        command = [
            "docker", "run", "--rm", "--name", name, "--read-only", "--tmpfs", "/tmp:rw,exec",
            "-e", "MAVEN_CONFIG=/tmp/.m2",  # the Maven image copies its settings there
            "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--pids-limit", "512",
            *_as_me(), "-e", "HOME=/tmp",
            "-e", "UV_PYTHON_DOWNLOADS=never", *env,
            "-v", f"{work}:/work", "-v", f"{self.cache}:/cache", "-w", "/work",
            *(() if network else ("--network", "none")),
            image, "sh", "-c", script,
        ]  # fmt: skip
        try:
            done = subprocess.run(command, capture_output=True, timeout=timeout, **TEXT)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "kill", name], capture_output=True, timeout=60)
            return Result(124, f"timed out after {timeout} s", timed_out=True)
        return Result(done.returncode, done.stdout + done.stderr)


class Local:
    name = "this machine, without a container: the tests can reach the network"
    isolated = False

    def __init__(self, cache: Path) -> None:
        self.cache = cache

    def run(self, work: Path, script: str, *, network: bool, timeout: int, image: str) -> Result:
        env = {key: os.environ[key] for key in SAFE_ENV if key in os.environ}
        env |= {"HOME": str(work / ".deprecify"), **dict(caches(str(self.cache)))}
        try:
            done = subprocess.run(["sh", "-c", script], cwd=work, env=env, capture_output=True,
                                  timeout=timeout, **TEXT)  # fmt: skip
        except subprocess.TimeoutExpired:
            return Result(124, f"timed out after {timeout} s", timed_out=True)
        except FileNotFoundError:  # Windows has no sh outside Git Bash and WSL
            return Result(127, NO_SH)
        return Result(done.returncode, done.stdout + done.stderr)

"""Run agents' programs against a mock of the API, in the sandbox.

Setup installs the suite's packages once, with the network. Then each program runs with no
network, beside its own mock server, which logs every request it gets (see deprecify.mock).
The programs are untrusted code: they only ever run in the sandbox.
"""

from __future__ import annotations

import json
import shlex
from dataclasses import dataclass
from importlib import resources
from pathlib import Path

from deprecify.agentcheck.model import Attempt
from deprecify.verify.mocks import ENV, _base
from deprecify.verify.python_tools import IMAGE

OUT = ".deprecify"
PORT = 4010
PER_PROGRAM = 60  # seconds each program may take


@dataclass
class Ran:
    calls: list[dict]  # the mock's log
    exit_code: int
    output: str


def prepare(work: Path, document: dict, packages: list[str], sandbox, timeout: int) -> str | None:
    """The mock and a virtual environment with the packages; why it failed, or None."""
    mock = work / OUT / "mock"
    mock.mkdir(parents=True, exist_ok=True)
    for name in ("server.py", "synth.py", "checks.py"):
        (mock / name).write_text(
            (resources.files("deprecify.mock") / name).read_text(encoding="utf-8"), encoding="utf-8"
        )
    (mock / "spec.json").write_text(json.dumps(document), encoding="utf-8")
    install = " ".join(shlex.quote(p) for p in ["requests", *packages])
    script = (
        f"uv venv -q .venv --python 3.12 && uv pip install -q --python .venv/bin/python {install}"
    )
    done = sandbox.run(
        work, script, network=True, timeout=timeout, image=IMAGE.format(python="3.12")
    )
    return None if done.code == 0 else f"installing {install} failed:\n{done.output[-2000:]}"


def _environment(provider: str, document: dict) -> str:
    url = f"http://127.0.0.1:{PORT}{_base(document)}"
    names = ["API_BASE_URL", *ENV.get(provider.lower(), ((), ""))[0]]
    keys = ["API_KEY", ENV.get(provider.lower(), ((), ""))[1]]
    return (
        " ".join(f"{n}={shlex.quote(url)}" for n in names)
        + " "
        + " ".join(f"{k}=mock" for k in keys if k)
    )


def run_all(
    work: Path, attempts: list[Attempt], provider: str, document: dict, sandbox, timeout: int
) -> list[Ran]:
    """Every attempt's program, one after another, in one container with no network."""
    lines = []
    for index, attempt in enumerate(attempts):
        folder = work / OUT / "attempts" / str(index)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "solution.py").write_text(attempt.code, encoding="utf-8")
        here = f"{OUT}/attempts/{index}"
        mock = f".venv/bin/python {OUT}/mock/server.py {OUT}/mock/spec.json {PORT}"
        program = f"timeout {PER_PROGRAM} .venv/bin/python {here}/solution.py"
        lines.append(
            f"DEPRECIFY_MOCK_LOG={here}/log.jsonl {mock} & m=$!; sleep 1; "
            f"env {_environment(provider, document)} {program} > {here}/out.txt 2>&1; "
            f"echo $? > {here}/exit; kill $m"
        )
    if lines:
        sandbox.run(
            work,
            "\n".join(lines),
            network=False,
            timeout=timeout,
            image=IMAGE.format(python="3.12"),
        )
    return [_read(work / OUT / "attempts" / str(i)) for i in range(len(attempts))]


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _read(folder: Path) -> Ran:
    log = folder / "log.jsonl"
    calls = [json.loads(line) for line in _text(log).splitlines() if line.strip()]
    code, output = _text(folder / "exit").strip(), _text(folder / "out.txt")
    return Ran(calls, int(code) if code.lstrip("-").isdigit() else -1, output[-2000:])

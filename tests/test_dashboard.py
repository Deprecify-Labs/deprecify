"""`deprecify ui`: the dashboard's data, its server's protections, and the command."""

import errno
import json
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from datetime import date
from importlib import resources
from pathlib import Path

import pytest
from starlette.testclient import TestClient
from typer.testing import CliRunner

from deprecify.cli import app as cli
from deprecify.deprecations import check
from deprecify.ui import serve
from deprecify.ui.report import to_dict
from deprecify.ui.server import ASSETS, create_app
from deprecify.ui.state import State

runner = CliRunner()
TOKEN = "test-token-0123456789"
BASE = "http://127.0.0.1:8787"
APP = """import openai
from openai import OpenAI

openai.ChatCompletion.create(model="gpt-4-32k", messages=[])
client = OpenAI()
client.models.list()
"""


def _repo(tmp_path: Path) -> Path:
    files = {
        "app.py": APP,
        "requirements.txt": "openai==0.28.1\nstripe>=7\n",
        "billing.py": "import stripe\nstripe.Customer.create(email='a@example.com')\n",
        ".env": "OPENAI_MODEL=gpt-4-32k\nOPENAI_API_KEY=sk-not-a-real-key\n",
    }
    for name, text in files.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    return tmp_path


def _run(root, exclude):
    return check(root, exclude=exclude, as_of=date(2026, 12, 13))


def _scanned(state: State) -> State:
    deadline = time.monotonic() + 30
    while state.scanning and time.monotonic() < deadline:
        time.sleep(0.02)
    assert not state.scanning, "the scan didn't finish"
    return state


def _state(tmp_path: Path, exclude=()) -> State:
    state = State(_repo(tmp_path), list(exclude), run=_run)
    assert state.rescan()
    return _scanned(state)


def _client(state: State) -> TestClient:
    app = create_app(state, TOKEN, serve.allowed_hosts("127.0.0.1", 8787))
    return TestClient(app, base_url=BASE, headers={"Authorization": f"Bearer {TOKEN}"})


def test_data_is_the_json_of_scan_and_check_plus_a_row_per_api(tmp_path):
    data = to_dict(_run(_repo(tmp_path), []))
    assert set(data) == {"scan", "check", "apis"}
    assert data["check"]["as_of"] == "2026-12-13" and data["scan"]["files_scanned"] == 2
    first, second = data["apis"]
    assert (first["provider"], first["version"], first["worst"]) == ("openai", "0.28.1", "overdue")
    assert first["findings"] and first["places"] >= 3 and first["files"] == 1
    assert (second["provider"], second["declared"]) == ("stripe", "stripe>=7")
    assert second["worst"] is None


def test_code_is_shown_only_for_files_the_scan_reported(tmp_path):
    state = _state(tmp_path)
    shown = state.snippet("app.py", 4)
    assert shown["start"] == 1 and shown["lines"][3].startswith("openai.ChatCompletion")
    assert len(shown["lines"]) == 6  # three lines either side, cut at both ends of the file
    env = state.snippet(".env", 1)  # a config file: only the line itself
    assert env["lines"] == ["OPENAI_MODEL=gpt-4-32k"]
    assert state.snippet(".env", 2) is None  # the key on the next line isn't a place
    assert state.snippet("app.py", 3) is None  # nor is a blank line in a reported file
    (tmp_path / "notes.txt").write_text("secret\n", encoding="utf-8")
    for file, line in [("notes.txt", 1), ("../app.py", 1), ("app.py", 0), ("app.py", 99)]:
        assert state.snippet(file, line) is None


def test_code_is_never_read_through_a_link_that_leaves_the_folder(tmp_path):
    outside = tmp_path / "outside.py"
    outside.write_text("import openai\nopenai.Model.list()\n", encoding="utf-8")
    root = tmp_path / "repo"
    root.mkdir()
    (root / "app.py").symlink_to(outside)
    state = State(root, [], run=_run)
    state.rescan()
    _scanned(state)
    assert state.data["scan"]["apis"], "the scan follows the link"
    assert state.snippet("app.py", 1) is None


def test_the_api_needs_the_token_and_the_page_does_not(tmp_path):
    client = _client(_state(tmp_path))
    page = client.get("/", headers={"Authorization": ""})
    assert page.status_code == 200 and "app.js" in page.text
    assert "default-src 'self'" in page.headers["content-security-policy"]
    assert page.headers["x-content-type-options"] == "nosniff"
    for auth in ("", "Bearer wrong", f"Basic {TOKEN}", TOKEN + "x"):
        assert client.get("/api/report", headers={"Authorization": auth}).status_code == 401
    assert client.get("/api/report").status_code == 200


def test_other_host_names_are_refused(tmp_path):
    client = _client(_state(tmp_path))
    assert client.get("/api/status", headers={"Host": "evil.example:8787"}).status_code == 400
    assert client.get("/", headers={"Host": "127.0.0.1"}).status_code == 400  # wrong port
    assert client.get("/api/status", headers={"Host": "localhost:8787"}).status_code == 200


def test_only_the_bundled_files_are_served(tmp_path):
    client = _client(_state(tmp_path))
    for name, media in ASSETS.items():
        response = client.get(f"/assets/{name}")
        assert response.status_code == 200 and response.headers["content-type"] == media
    for name in ("server.py", "..%2Fserver.py", "missing.js"):
        assert client.get(f"/assets/{name}").status_code == 404


def test_report_code_and_rescan(tmp_path):
    state = _state(tmp_path)
    client = _client(state)
    report = client.get("/api/report").json()
    assert report["status"]["state"] == "ready" and report["apis"][0]["provider"] == "openai"
    assert client.get("/api/code", params={"file": "app.py", "line": "4"}).status_code == 200
    for params in ({"file": "app.py", "line": "x"}, {"file": "notes.txt", "line": "1"}, {}):
        assert client.get("/api/code", params=params).status_code == 404
    for body in ([], {"exclude": "tests"}, {"exclude": [1]}, {"exclude": ["x" * 201]}):
        assert client.post("/api/rescan", json=body).status_code == 400
    assert client.post("/api/rescan", content=b"{").status_code == 400
    response = client.post("/api/rescan", json={"exclude": ["billing.py", " "]})
    assert response.status_code == 202 and response.json()["exclude"] == ["billing.py"]
    _scanned(state)
    providers = [row["provider"] for row in client.get("/api/report").json()["apis"]]
    assert providers == ["openai", "stripe"]  # stripe is still declared in requirements.txt
    assert client.get("/api/code", params={"file": "billing.py", "line": "2"}).status_code == 404


def test_the_page_waits_while_the_first_scan_runs(tmp_path):
    release = threading.Event()

    def slow(root, exclude):
        release.wait(10)
        return _run(root, exclude)

    state = State(_repo(tmp_path), [], run=slow)
    state.rescan()
    client = _client(state)
    assert client.get("/api/report").status_code == 202
    assert client.post("/api/rescan", json={}).status_code == 409  # one scan at a time
    release.set()
    _scanned(state)
    assert client.get("/api/report").status_code == 200


def test_a_failed_scan_is_reported(tmp_path):
    def broken(root, exclude):
        raise RuntimeError("disk on fire")

    state = State(tmp_path, [], run=broken)
    state.rescan()
    _scanned(state)
    response = _client(state).get("/api/report")
    assert response.status_code == 503 and "disk on fire" in response.json()["error"]


def test_the_page_never_builds_html_from_strings():
    script = (resources.files("deprecify.ui") / "static" / "app.js").read_text(encoding="utf-8")
    for risky in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval("):
        assert risky not in script
    page = (resources.files("deprecify.ui") / "static" / "index.html").read_text(encoding="utf-8")
    assert "<script>" not in page and "style=" not in page  # the CSP allows neither
    assert not re.search(r"(src|href)=\"https?:", page)  # nothing loaded from the web


def test_bind_moves_on_when_the_port_is_taken():
    taken = serve.bind("127.0.0.1", 0)
    port = taken.getsockname()[1]
    try:
        sock = serve.bind("127.0.0.1", port)
        assert sock.getsockname()[1] != port
        sock.close()
    finally:
        taken.close()
    assert serve.allowed_hosts("0.0.0.0", 80) is None
    assert "[::1]:8787" in serve.allowed_hosts("127.0.0.1", 8787)


def test_bind_gives_up_after_twenty_ports(monkeypatch):
    def busy(self, address):
        raise OSError(errno.EADDRINUSE, "in use")

    monkeypatch.setattr(socket.socket, "bind", busy)
    with pytest.raises(OSError, match="all in use"):
        serve.bind("127.0.0.1", 9000)


def test_run_prints_the_link_and_opens_the_browser(tmp_path, monkeypatch):
    opened, said = [], []

    def fake_run(self, sockets=None):
        self.started = True
        time.sleep(0.2)  # long enough for the browser thread to see it
        sockets[0].close()

    monkeypatch.setattr(serve.uvicorn.Server, "run", fake_run)
    monkeypatch.setattr(serve.webbrowser, "open", opened.append)
    serve.run(tmp_path, host="127.0.0.1", port=0, exclude=[], password=None,
              open_browser=True, say=said.append)  # fmt: skip
    assert re.fullmatch(r"Deprecify dashboard: http://127\.0\.0\.1:\d+/#token=[\w-]{32}", said[0])
    assert opened == [said[0].split(": ", 1)[1]]
    serve.run(tmp_path, host="::1", port=0, exclude=[], password="a-long-password",
              open_browser=False, say=said.append)  # fmt: skip
    assert "token" not in said[2] and "[::1]" in said[2]
    serve.run(tmp_path, host="0.0.0.0", port=0, exclude=[], password="a-long-password",
              open_browser=True, say=said.append)  # fmt: skip
    assert "every network address" in said[4] and "0.0.0.0" not in said[4]
    assert len(opened) == 1  # no browser for a server shared with the network


def test_the_command_checks_its_options(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(serve, "run", lambda root, **kw: calls.append((root, kw)))
    result = runner.invoke(cli, ["ui", str(tmp_path), "--no-browser", "-x", "tests"])
    assert result.exit_code == 0, result.output
    assert calls[0][1]["exclude"] == ["tests"] and calls[0][1]["open_browser"] is False
    for args, error in [
        (["--host", "0.0.0.0"], "set a --password"),
        (["--password", "short"], "at least 12"),
        (["--port", "70000"], "between 0 and 65535"),
    ]:
        result = runner.invoke(cli, ["ui", str(tmp_path), *args])
        assert result.exit_code == 2 and error in result.output
    env = {"DEPRECIFY_UI_PASSWORD": "a-long-password"}
    assert runner.invoke(cli, ["ui", str(tmp_path), "--host", "0.0.0.0"], env=env).exit_code == 0
    assert runner.invoke(cli, ["ui", str(tmp_path / "missing")]).exit_code == 2


def test_the_command_says_how_to_install_the_extra(tmp_path, monkeypatch):
    for module in ("deprecify.ui.serve", "starlette"):
        monkeypatch.setitem(__import__("sys").modules, module, None)
    result = runner.invoke(cli, ["ui", str(tmp_path)])
    assert result.exit_code == 2 and "the dashboard needs the 'ui' extra" in result.output
    assert "pip install" in result.output and '"deprecify[ui]"' in result.output


def test_a_port_in_use_is_reported(tmp_path, monkeypatch):
    def refuse(*args, **kwargs):
        raise OSError("ports 8787 to 8806 are all in use")

    monkeypatch.setattr(serve, "run", refuse)
    result = runner.invoke(cli, ["ui", str(tmp_path)])
    assert result.exit_code == 2 and "all in use" in result.output


def test_the_real_dashboard_opens_within_ten_seconds(tmp_path):
    """The command as a user runs it: a real server on a free port, then the page and data."""
    started = time.monotonic()
    command = [sys.executable, "-c", "from deprecify.cli import app; app()", "ui",
               str(_repo(tmp_path)), "--no-browser", "--port", "0"]  # fmt: skip
    process = subprocess.Popen(
        command, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace"
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # no proxies
    try:
        url = process.stderr.readline().split(": ", 1)[1].strip()
        base, token = url.split("#token=")
        request = urllib.request.Request(base + "api/report")
        request.add_header("Authorization", f"Bearer {token}")
        while time.monotonic() - started < 10:
            try:
                with opener.open(request, timeout=1) as response:
                    if response.status == 200:
                        report = json.load(response)
                        break
            except OSError:
                pass  # not listening yet
            time.sleep(0.05)
        else:
            pytest.fail("the dashboard didn't serve its data within 10 seconds")
        assert report["apis"][0]["provider"] == "openai"
        with opener.open(base, timeout=1) as response:
            assert b"/assets/app.js" in response.read()
    finally:
        process.terminate()
        process.wait(10)


# ---- Model changes ----------------------------------------------------------------


NO_TOKEN = {"Authorization": ""}


def _saved(root: Path, name: str = "a", **changes) -> dict:
    from deprecify.compare import example, result, setup

    run = setup.example(root / "answers")
    run.prompts = example.prompts()[:3]
    run.name = name
    found = run.compare() if not changes else {**_saved(root, name), **changes}
    result.save(found, root)
    return found


def test_comparisons_and_retiring_models_are_listed(tmp_path: Path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "bot.py").write_text('import openai\nX = dict(model="gpt-4o")\n', encoding="utf-8")
    state = State(_repo(tmp_path), [], run=_run)
    assert _client(state).get("/api/comparisons").json()["results"] == []
    state.rescan()
    _scanned(state)
    _saved(tmp_path)
    data = _client(state).get("/api/comparisons").json()
    assert [r["file"] for r in data["results"]] == ["a--example-old-model--example-new-model"]
    row = next(r for r in data["switches"] if r["old"] == "gpt-4o")
    assert row["new"] == "gpt-6-luna" and row["places"] == 1 and row["sunset"] == "2027-01-14"


def test_comparisons_need_the_token(tmp_path: Path):
    assert _client(State(tmp_path, [])).get("/api/comparisons", headers=NO_TOKEN).status_code == 401


def test_files_that_are_not_comparisons_are_left_out(tmp_path: Path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    good = _saved(tmp_path)
    folder = tmp_path / ".deprecify" / "compare"
    bad = [[], {}, {**good, "version": 99}, {**good, "items": [{"id": 1}]}, {**good, "old": {}}]
    for number, data in enumerate(bad):
        (folder / f"bad{number}.json").write_text(json.dumps(data), encoding="utf-8")
    (folder / "half.json").write_text('{"version": 1', encoding="utf-8")
    data = _client(State(tmp_path, [])).get("/api/comparisons").json()
    assert len(data["results"]) == 1


@pytest.mark.skipif(sys.platform == "win32", reason="links need extra rights on Windows")
def test_a_link_out_of_the_folder_is_not_followed(tmp_path: Path, monkeypatch):
    outside, root = tmp_path / "outside", tmp_path / "root"
    for folder in (outside, root):
        folder.mkdir()
    monkeypatch.chdir(outside)
    _saved(outside)
    (root / ".deprecify").symlink_to(outside / ".deprecify")
    data = _client(State(root, [])).get("/api/comparisons").json()
    assert data["results"] == []

"""Every test gets its own data folder, so none reads or writes the one of whoever runs them,
and none downloads the security list: tests that need one make their own (`security_list`)."""

import json
from datetime import UTC, datetime

import pytest

from tools.advisories.build import write


@pytest.fixture(autouse=True)
def data_folder(tmp_path_factory, monkeypatch):
    folder = tmp_path_factory.mktemp("data")
    monkeypatch.setenv("DEPRECIFY_DATA", str(folder))
    monkeypatch.setenv("DEPRECIFY_ADVISORIES", str(folder / "no-list"))
    return folder


def known(name, severity="high", ranges=(("0", "2.0.0", ""),), versions=(), id="GHSA-1111", **more):
    """One row of the list, as tools/advisories/osv.py writes it."""
    return [id, more.get("cve", ""), severity, more.get("title", f"A weakness in {name}"),
            more.get("date", "2026-01-02"), [list(r) for r in ranges], list(versions)]  # fmt: skip


@pytest.fixture
def security_list(tmp_path_factory, monkeypatch):
    """security_list(pypi={"known": {...}, "harmful": {...}}): publish this list in a folder."""

    def publish(made=None, **registries):
        folder = tmp_path_factory.mktemp("list")
        empty = {"known": {}, "harmful": {}}
        lists = {name: empty | registries.get(name, {}) for name in ("pypi", "npm", "maven")}
        write(json.loads(json.dumps(lists)), folder, made or datetime.now(UTC))
        monkeypatch.setenv("DEPRECIFY_ADVISORIES", str(folder))
        return folder

    return publish

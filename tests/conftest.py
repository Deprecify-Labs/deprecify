"""Every test gets its own data folder, so none reads or writes the one of whoever runs them."""

import pytest


@pytest.fixture(autouse=True)
def data_folder(tmp_path_factory, monkeypatch):
    folder = tmp_path_factory.mktemp("data")
    monkeypatch.setenv("DEPRECIFY_DATA", str(folder))
    return folder

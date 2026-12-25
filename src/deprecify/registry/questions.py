"""What is asked of a registry about one package. When its page names no licence, the licence
file inside the package is read."""

from __future__ import annotations

import io
import re
import tarfile
from collections.abc import Callable
from dataclasses import replace

from deprecify.known_apis import MAVEN, NPM, PYPI
from deprecify.licences import UNKNOWN
from deprecify.licences.texts import FILE, one
from deprecify.registry import maven, npm, pypi
from deprecify.registry.archive import wheel
from deprecify.registry.model import About
from deprecify.registry.pypi import Get

READ = {PYPI: pypi, NPM: npm, MAVEN: maven}
_INFO = re.compile(r"\.dist-info/(licenses/)?([^/]+)$")
_WRONG = (OSError, ValueError, KeyError, TypeError, AttributeError, tarfile.TarError)


def _of_wheel(get: Get, name: str, version: str) -> list[str]:
    archive = wheel(get, name, version)
    files = archive.namelist() if archive else []
    named = [f for f in files if (at := _INFO.search(f)) and FILE.match(at[2])]
    return [archive.read(file).decode("utf-8", "replace") for file in named]


def _of_tarball(get: Get, name: str, version: str) -> list[str]:
    body = npm.tarball(get, name, version)
    if body is None:
        return []
    with tarfile.open(fileobj=io.BytesIO(body), mode="r:gz") as archive:  # nothing is written
        named = [m for m in archive if m.isfile() and m.name.count("/") == 1
                 and FILE.match(m.name.partition("/")[2])]  # fmt: skip
        return [archive.extractfile(m).read().decode("utf-8", "replace") for m in named]


_TEXTS = {PYPI: _of_wheel, NPM: _of_tarball}


def _sure(get: Get, ecosystem: str, name: str, version: str, about: About | None) -> About | None:
    if about is None or about.licence:
        return about
    if ecosystem not in _TEXTS:
        return replace(about, licence=UNKNOWN)
    try:
        return replace(about, licence=one(_TEXTS[ecosystem](get, name, version)) or UNKNOWN)
    except _WRONG:
        return about  # it's asked again the next time


def about(ecosystem: str, name: str, version: str) -> Callable:
    def ask(get: Get) -> About | None:
        return _sure(get, ecosystem, name, version, READ[ecosystem].about(get, name, version))

    return ask


def newest(ecosystem: str, name: str) -> Callable:
    def ask(get: Get) -> tuple[str, About] | None:
        found = READ[ecosystem].newest(get, name)
        return found and (found[0], _sure(get, ecosystem, name, *found))

    return ask

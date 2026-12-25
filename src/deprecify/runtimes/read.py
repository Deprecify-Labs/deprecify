"""The version that one file names, for each kind of file that can name one."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator

from deprecify.runtimes.versions import short

PYTHON, NODE, JAVA = "python", "node", "java"
_FILES = {".python-version": PYTHON, "runtime.txt": PYTHON, ".nvmrc": NODE,
          ".node-version": NODE, ".java-version": JAVA}  # fmt: skip
_TOOLS = {"python": PYTHON, "nodejs": NODE, "node": NODE, "java": JAVA}  # .tool-versions
_IMAGE = re.compile(
    r"^\s*FROM\s+(?:--\S+\s+)*(?:[\w.-]+(?::\d+)?/)*([\w.-]+):([\w.+-]+)", re.I | re.M
)
_IMAGES = {"python": PYTHON, "node": NODE, "eclipse-temurin": JAVA, "openjdk": JAVA,
           "amazoncorretto": JAVA, "ibm-semeru-runtimes": JAVA, "azul-zulu": JAVA}  # fmt: skip
_SETUP = re.compile(
    r"^\s*-?\s*(python|node|java)-version\s*:\s*(\[[^\]]*\]|[^\n#]*)((?:\n\s+-[^\n:]*)*)", re.M
)
_POM = re.compile(
    r"<(?:maven\.compiler\.release|maven\.compiler\.source|java\.version|release)>\s*([\d.]+)\s*</"
)
_GRADLE = re.compile(
    r"(?:JavaLanguageVersion\.of\(|JavaVersion\.VERSION_|(?:source|target)Compatibility\s*=\s*"
    r"['\"]?)([\d._]+)"
)


def _lines(text: str, found: re.Match, group: int) -> int:
    return text.count("\n", 0, found.start(group)) + 1


def _workflow(text: str) -> Iterator[tuple[str, str, int]]:
    """A job that tests several versions is making sure of them: only when it tests nothing
    newer than an old one does the project depend on that one. So the newest is what counts."""
    newest: dict[str, tuple] = {}
    for found in _SETUP.finditer(text):
        language = found[1]
        for one in re.findall(r"[\w.*-]+", re.sub(r"\n\s+-", " ", found[2] + found[3])):
            version = short(language, one)
            if version and (rank := tuple(int(n) for n in version.split("."))):
                best = newest.get(language)
                if best is None or rank > best[0]:
                    newest[language] = (rank, version, _lines(text, found, 2))
    for language, (_, version, line) in newest.items():
        yield language, version, line


def _docker(name: str) -> bool:
    name = name.lower()
    return name.startswith(("dockerfile", "containerfile")) or name.endswith(".dockerfile")


def read(name: str, file: str, text: str) -> Iterator[tuple[str, str, int]]:
    if name in _FILES:
        said = next((line for line in text.splitlines() if line.strip()[:1] not in ("", "#")), "")
        yield _FILES[name], short(_FILES[name], said), 1
    elif name == ".tool-versions":
        for i, line in enumerate(text.splitlines(), 1):
            tool, _, version = line.strip().partition(" ")
            if tool in _TOOLS:
                yield _TOOLS[tool], short(_TOOLS[tool], version), i
    elif _docker(name):
        for found in _IMAGE.finditer(text):
            if language := _IMAGES.get(found[1].lower()):
                yield language, short(language, found[2]), _lines(text, found, 1)
    elif ".github/workflows/" in f"/{file}":
        yield from _workflow(text)
    elif name == "pom.xml":
        for found in _POM.finditer(text):
            yield JAVA, short(JAVA, found[1]), _lines(text, found, 1)
    elif name.startswith("build.gradle"):
        for found in _GRADLE.finditer(text):
            yield JAVA, short(JAVA, found[1].replace("_", ".")), _lines(text, found, 1)
    elif name == "package.json":
        wants = (json.loads(text).get("engines") or {}).get("node", "")
        exact = wants.strip().removesuffix(".x") if isinstance(wants, str) else ""
        at = text.find('"node"')
        yield NODE, short(NODE, exact), text.count("\n", 0, at) + 1
    elif name == "Pipfile" and (found := re.search(r'python_version\s*=\s*"([\d.]+)"', text)):
        yield PYTHON, short(PYTHON, found[1]), _lines(text, found, 1)


def wanted(name: str, file: str) -> bool:
    known = (*_FILES, ".tool-versions", "pom.xml", "package.json", "Pipfile")
    if name in known or name.startswith("build.gradle") or _docker(name):
        return True
    return ".github/workflows/" in f"/{file}" and name.endswith((".yml", ".yaml"))

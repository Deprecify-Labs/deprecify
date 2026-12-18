"""pyproject.toml, setup.cfg and setup.py (read as a syntax tree, never run)."""

from __future__ import annotations

import ast
import configparser
import tomllib
from pathlib import Path

from deprecify.models import Dependency
from deprecify.scanner.manifests.requirements import from_requirements, spec_text


def read_pyproject(path: Path, root: Path) -> list[Dependency]:
    data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    source = path.relative_to(root).as_posix()

    project = data.get("project", {})
    requirements = list(project.get("dependencies", []))
    for group in project.get("optional-dependencies", {}).values():
        requirements.extend(group)
    for group in data.get("dependency-groups", {}).values():
        requirements.extend(item for item in group if isinstance(item, str))
    deps = from_requirements(requirements, source)

    poetry = data.get("tool", {}).get("poetry", {})
    tables = [poetry.get("dependencies", {}), poetry.get("dev-dependencies", {})]
    tables += [group.get("dependencies", {}) for group in poetry.get("group", {}).values()]
    for table in tables:
        for name, spec in table.items():
            if name.lower() != "python":
                deps.append(Dependency(name, spec_text(spec), source))
    return deps


def read_setup_cfg(path: Path, root: Path) -> list[Dependency]:
    parser = configparser.ConfigParser(interpolation=None)
    parser.read_string(path.read_text(encoding="utf-8-sig"))
    lines: list[str] = []
    if parser.has_option("options", "install_requires"):
        lines += parser.get("options", "install_requires").splitlines()
    if parser.has_section("options.extras_require"):
        for key in parser["options.extras_require"]:
            lines += parser.get("options.extras_require", key).splitlines()
    return from_requirements(lines, path.relative_to(root).as_posix())


def read_setup_py(path: Path, root: Path) -> list[Dependency]:
    """Read literal `install_requires` and `extras_require` from a setup() call."""
    tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
    lines: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
        if name != "setup":
            continue
        for keyword in node.keywords:
            if keyword.arg == "install_requires":
                lines += literal_strings(keyword.value)
            elif keyword.arg == "extras_require" and isinstance(keyword.value, ast.Dict):
                for value in keyword.value.values:
                    lines += literal_strings(value)
    return from_requirements(lines, path.relative_to(root).as_posix())


def literal_strings(node: ast.AST) -> list[str]:
    if isinstance(node, (ast.List, ast.Tuple)):
        return [
            e.value for e in node.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)
        ]
    return []

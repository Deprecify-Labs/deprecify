"""pom.xml, with ${properties} resolved. Files that declare entities are refused."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ElementTree
from pathlib import Path

from deprecify.known_apis import MAVEN
from deprecify.models import Dependency


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _child_text(element: ElementTree.Element, name: str) -> str:
    for child in element:
        if _local(child.tag) == name:
            return (child.text or "").strip()
    return ""


def read_pom(path: Path, root: Path) -> list[Dependency]:
    """pom.xml: <dependencies>, <dependencyManagement> and profiles. ${properties} resolved."""
    text = path.read_text(encoding="utf-8-sig")
    if "<!ENTITY" in text:
        raise ValueError("entity declarations are not allowed in pom.xml")
    project = ElementTree.fromstring(text)
    source = path.relative_to(root).as_posix()
    properties = {
        "project.version": _child_text(project, "version"),
        "version": _child_text(project, "version"),
    }
    for element in project.iter():
        if _local(element.tag) == "properties":
            for prop in element:
                properties[_local(prop.tag)] = (prop.text or "").strip()

    def expand(value: str) -> str:
        for _ in range(5):  # properties may refer to other properties
            expanded = re.sub(
                r"\$\{([^}]+)\}", lambda m: properties.get(m.group(1), m.group(0)), value
            )
            if expanded == value:
                break
            value = expanded
        return value

    deps = []
    for element in project.iter():
        if _local(element.tag) != "dependency":
            continue
        group, artifact = _child_text(element, "groupId"), _child_text(element, "artifactId")
        if group and artifact:
            name = f"{expand(group)}:{expand(artifact)}"
            version = expand(_child_text(element, "version"))
            deps.append(Dependency(name, version, source, ecosystem=MAVEN))
    return deps

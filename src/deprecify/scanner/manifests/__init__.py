"""Read declared and locked dependencies from manifests and lockfiles.

  * Python:                requirements*.txt, pyproject.toml, setup.cfg, setup.py, Pipfile,
                           uv.lock, poetry.lock, Pipfile.lock
  * JavaScript/TypeScript: package.json, package-lock.json, npm-shrinkwrap.json, yarn.lock,
                           pnpm-lock.yaml
  * Java:                  pom.xml, build.gradle(.kts), gradle/libs.versions.toml,
                           gradle.lockfile

Every format is parsed statically: `setup.py` and Gradle build scripts are read
as text and never executed, and Maven files with entity declarations are refused.
"""

from __future__ import annotations

from deprecify.scanner.manifests.pypi import read_pyproject
from deprecify.scanner.manifests.readers import is_manifest, read_manifests
from deprecify.scanner.manifests.requirements import parse_requirement, read_requirements

__all__ = [
    "is_manifest",
    "parse_requirement",
    "read_manifests",
    "read_pyproject",
    "read_requirements",
]

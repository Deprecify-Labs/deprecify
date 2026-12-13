"""Scan a repository for the APIs its code depends on.

* `files`:       which files to read, and the scanner for each language
* `python`, `javascript`, `java`: one package per language, each a layered visitor
* `manifests`:   declared and locked dependencies, from 16 manifest and lockfile formats
* `core`:        `scan()`, which puts them together into a `ScanReport`
"""

from __future__ import annotations

from deprecify.scanner.core import scan

__all__ = ["scan"]

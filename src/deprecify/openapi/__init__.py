"""`deprecify diff`: compare two versions of an OpenAPI 3.x spec and classify each change.

**Breaking** changes can make existing client code fail, **deprecations** are still
working but marked for removal (with the date, when the spec gives one), and **safe**
changes are additions and relaxations.
"""

from __future__ import annotations

from deprecify.openapi.load import SpecError, load_spec
from deprecify.openapi.model import BREAKING, DEPRECATION, LEVELS, SAFE, Change, DiffReport
from deprecify.openapi.operations import diff_documents


def diff(old: str, new: str) -> DiffReport:
    """Compare the specs at two paths or https URLs. Raises SpecError."""
    return diff_documents(load_spec(old), load_spec(new), old, new)


__all__ = [
    "BREAKING", "DEPRECATION", "LEVELS", "SAFE", "Change", "DiffReport", "SpecError",
    "diff", "diff_documents", "load_spec",
]  # fmt: skip

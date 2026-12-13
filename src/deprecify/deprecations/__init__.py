"""The deprecation knowledge base, and `check`, which matches it against code.

Each provider has a TOML file in `data/`. Every entry cites the provider's own
announcement, says when the change takes effect, what replaces it, and how to
find affected code: SDK symbols, HTTP endpoints, model IDs or a whole SDK.
"""

from deprecify.deprecations.check import check
from deprecify.deprecations.deadlines import BUCKETS, FAIL_ON, bucket, days_left, when
from deprecify.deprecations.loader import load
from deprecify.deprecations.model import KINDS, CheckReport, Deprecation, Finding, KnowledgeBase
from deprecify.deprecations.validate import KnowledgeBaseError

__all__ = [
    "BUCKETS", "FAIL_ON", "KINDS", "CheckReport", "Deprecation", "Finding", "KnowledgeBase",
    "KnowledgeBaseError", "bucket", "check", "days_left", "load", "when",
]  # fmt: skip

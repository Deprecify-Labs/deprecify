"""Move a requirement in a manifest to the version range a recipe's code needs."""

from __future__ import annotations

import re

LOCKFILES = ("poetry.lock", "uv.lock", "Pipfile.lock", "pdm.lock", "requirements.lock",
             "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lock")  # fmt: skip

# requirements.txt: `openai==0.28.1`, `openai[datalib]>=0.27 ; python_version > "3.8"`
_REQUIREMENT = r"(?im)^(\s*{name}(?:\[[^\]]*\])?)(?:\s*[<>=!~^][^;#\n]*?)?(?=\s*(?:;|#|$))"
# pyproject.toml, PEP 621 list: "openai>=0.27,<1",
_PEP621 = r"""(?im)(["']{name}(?:\[[^\]]*\])?)\s*[<>=!~^][^"';]*(?=["';])"""
# pyproject.toml, Poetry table: openai = "^0.27.1" or openai = {{version = "^0.27"}}
_POETRY = r"""(?im)^(\s*{name}\s*=\s*(?:\{{[^}}\n]*version\s*=\s*)?["'])[^"']*(["'])"""


def set_requirement(text: str, file: str, package: str, spec: str) -> str:
    """`text` with every requirement on `package` moved to `spec` (such as ">=1,<2")."""
    if file.endswith("package.json"):  # "openai": "^3.3.0", wherever it's declared
        npm = rf'("{re.escape(package)}"\s*:\s*")[^"]*(")'
        return re.sub(npm, lambda m: m.group(1) + spec + m.group(2), text)
    name = re.escape(package).replace(r"\-", "[-_.]").replace("_", "[-_.]")
    if file.endswith(".txt") or file.endswith(".in"):
        return re.sub(_REQUIREMENT.format(name=name), lambda m: m.group(1) + spec, text)
    if file.endswith("Pipfile"):  # the same table as Poetry's: openai = "~=0.27"
        return re.sub(_POETRY.format(name=name), lambda m: m.group(1) + spec + m.group(2), text)
    if file.endswith("pyproject.toml"):
        text = re.sub(_PEP621.format(name=name), lambda m: m.group(1) + spec, text)
        return re.sub(_POETRY.format(name=name), lambda m: m.group(1) + spec + m.group(2), text)
    return text
